from collections import deque
import threading
import queue
from time import sleep
import logging
import hmx.logger as HxLogger
import time

# HAL, SPI Master
from hmx.spi import SpiMaster
from hmx.spi import SpiGpio

# Utilities for handling Hex data
from hmx.hmx_utils import fetch_bytes_pattern, dump_bytes, byte2str

# Set Logger
Log = logging.getLogger(HxLogger.SPI_MST_PKT)

PKT_HEADER_SIZE = 7
PKT_TYPE_OFFSET = 2
PKT_LENGTH_OFFSET = 3
PKT_LENGTH_SIZE = 4

PKT_TYPE_JPG = 0x01
PKT_TYPE_META = 0x13
PKT_TYPE_RAW = 0x16
PKT_TYPE_PDM = 0x90

# The thread for collecting Rx data.
class SpiMasterRxPacketsHandler(threading.Thread):
    def __init__(self, name):
        # Thread settings.
        threading.Thread.__init__(self)
        self.name = name
        self.queue = queue.Queue()
        self.mutex = threading.Lock()
        self.stop = False
        # HAL SPi Master Interface.
        self.spi = SpiMaster()
        # Rx Buffer settings.
        self.sync_bytes = bytes([0xc0, 0x5a])
        self.rx_buffer = bytearray()
        # The queues which is registered for receiving packets.
        self.jpg_pkt_queue = None
        self.meta_pkt_queue = None
        self.raw_pkt_queue = None
        self.pdm_pkt_queue = None
        self.gpio = SpiGpio()
    def run(self):
        Log.debug("Starting thread '%s'" % self.name)
        # Log.debug('rx_buffer_len0 = %d' % len(self.rx_buffer))
        JPG_Received = False
        cnt1 = 1
        cnt2 = 1
        header_pos = None
        time1 = time.time()
        time2 = time1
        time3 = time1
        time4 = time1
        while not self.stop:
            # Collecting Rx Data.
            spi_busy = self.gpio.readGPIO3()
            if (spi_busy != 0):
                print("GPIO=", spi_busy)
            # if (True):
                rx_buf = self.spi.getRxBuffer(1024)
                if (rx_buf != None):
                    self.rx_buffer.extend(rx_buf)
                    # Log.debug('rx_buffer_len = %d' % len(self.rx_buffer))
                    # Log.debug('currently have %d rx data in buffer.' % len(self.rx_buffer))
                    # Fetch WE-I packets and forward it to application through message queue.
                    header_pos = fetch_bytes_pattern(self.rx_buffer, self.sync_bytes)
                    if header_pos == None:
                        # Log.debug("Remove buffer data")
                        # Log.debug(' '.join('{:02X}'.format(x) for x in self.rx_buffer[0:len(self.rx_buffer)-1]))
                        del self.rx_buffer[0:len(self.rx_buffer)-1]

                    while header_pos != None:
                        # Log.debug('header_pos=%d rx_buffer size=%d' % (header_pos, len(self.rx_buffer)))
                        if (header_pos + PKT_HEADER_SIZE < len(self.rx_buffer)):
                            if (self.rx_buffer[header_pos+PKT_TYPE_OFFSET]==PKT_TYPE_JPG) or (self.rx_buffer[header_pos+PKT_TYPE_OFFSET]==PKT_TYPE_META):
                                payload_len = int.from_bytes(self.rx_buffer[header_pos+PKT_LENGTH_OFFSET:header_pos+PKT_LENGTH_OFFSET+PKT_LENGTH_SIZE], byteorder='little')
                                if header_pos + PKT_HEADER_SIZE + payload_len <= len(self.rx_buffer):
                                    # Log.debug('payload_len = %d' % payload_len)
                                    # According the Packet Type to forward the packet to specific queue.
                                    pkt_type = self.rx_buffer[header_pos+PKT_TYPE_OFFSET]
#                                    Log.debug('pkt_type = %s' % byte2str(pkt_type))
                                    if (pkt_type == PKT_TYPE_JPG) and (self.jpg_pkt_queue):
                                        time2 = time1
                                        time1 = time.time()
                                        self.jpg_pkt_queue.put(self.rx_buffer[header_pos+PKT_HEADER_SIZE:header_pos+PKT_HEADER_SIZE+payload_len])
                                        # Log.debug('%s put JPG into queue.counter:%d size:%d' %(time.strftime('%H:%M:%S',time.localtime(time1)), cnt1, payload_len))
                                        # if (time1 - time2) >= 2:
                                        #     Log.debug(' '.join('{:02X}'.format(x) for x in self.rx_buffer[header_pos+PKT_HEADER_SIZE:header_pos+PKT_HEADER_SIZE+payload_len]))
                                        cnt1 += 1
                                        if (JPG_Received == False):
                                            JPG_Received = True
                                    elif (pkt_type == PKT_TYPE_META) and (self.meta_pkt_queue) and (JPG_Received):
                                        time4 = time3
                                        time3 = time.time()
                                        self.meta_pkt_queue.put(self.rx_buffer[header_pos+PKT_HEADER_SIZE:header_pos+PKT_HEADER_SIZE+payload_len])
                                        # Log.debug('%s put META into queue.counter:%d size:%d'%(time.strftime('%H:%M:%S',time.localtime(time3)), cnt2, payload_len))
                                        # if(time3 - time4) >= 2:
                                        #     Log.debug(' '.join('{:02X}'.format(x) for x in self.rx_buffer[header_pos+PKT_HEADER_SIZE:header_pos+PKT_HEADER_SIZE+payload_len]))
                                        cnt2 += 1
                                    elif (pkt_type == PKT_TYPE_RAW) and (self.raw_pkt_queue):
                                        self.raw_pkt_queue.put(self.rx_buffer[header_pos+PKT_HEADER_SIZE:header_pos+PKT_HEADER_SIZE+payload_len])
                                        Log.debug('put RAW into queue.')
                                    elif (pkt_type == PKT_TYPE_PDM) and (self.pdm_pkt_queue):
                                        self.pdm_pkt_queue.put(self.rx_buffer[header_pos+PKT_HEADER_SIZE:header_pos+PKT_HEADER_SIZE+payload_len])
                                        Log.debug('put PDM into queue.')
                                    # Remove the shipped packets from rx_buffer.
                                    # del self.rx_buffer[0:header_pos+PKT_HEADER_SIZE+payload_len]
                                    # Log.debug("Remove payload data")
                                    # if ((time1 - time2) >= 2) or ((time3 - time4) >= 2):
                                    #     Log.debug(' '.join('{:02X}'.format(x) for x in self.rx_buffer[0:header_pos+PKT_HEADER_SIZE+payload_len]))
                                    del self.rx_buffer[0:header_pos+PKT_HEADER_SIZE+payload_len]
                                    header_pos = None   # read more rx 
                                else:
                                    if (payload_len > 30 * 1024):   #if size is bigger than 30K
                                        # Log.debug("Payload size too big !!!!!!!!:%d" %payload_len)
                                        # Log.debug(' '.join('{:02X}'.format(x) for x in self.rx_buffer[0:header_pos+PKT_HEADER_SIZE]))
                                        del self.rx_buffer[0:header_pos+PKT_HEADER_SIZE]
                                        header_pos = None   # skip wrong payload size header
                                    else:    
                                        # Log.debug('in-complete payload_len = %x' % payload_len)
                                        header_pos = None # In-complete packets, treat as no header and waiting for rx.

                            else:
                                # del self.rx_buffer[0:header_pos+PKT_HEADER_SIZE]   This may remove in accident for C0 5A in PLT_HEADER_SIZE
                                del self.rx_buffer[0:header_pos+PKT_TYPE_OFFSET - 1]    # remove up to sync header
                                header_pos = None # In-complete packets, treat as no header and waiting for rx.
                        else:
                            header_pos = None   # read more rx 
                        sleep(0.01)    # for while loop
                    sleep(0.01)     # header_pos = None
                else:
                    sleep(0.001)    # rx_buf = None
                # Log.debug("+(%s)" % rx_buf)    
            else:
                sleep(0.001)    # True or spi_busy ==False
            #     Log.debug("-(%d)" % spi_busy)    
        # Close SPI interface.
        self.spi.close()
        self.gpio.close()
        Log.debug("Thread '%s' is stopped." % self.name)
    
    def get_ft4222_hnd(self):
        return self.spi.get_dev_hnd()
    
    # Register the queue for forwarding the packets.
    def reg_jpg_pkt_queue(self, pkt_queue):
        self.jpg_pkt_queue = pkt_queue
    
    def reg_meta_pkt_queue(self, pkt_queue):
        self.meta_pkt_queue = pkt_queue
    
    def reg_raw_pkt_queue(self, raw_queue):
        self.raw_pkt_queue = raw_queue

    def reg_pdm_pkt_queue(self, queue):
        self.pdm_pkt_queue = queue

    def leave(self):
        Log.debug("Stopping thread '%s'" % self.name)
        self.stop = True


