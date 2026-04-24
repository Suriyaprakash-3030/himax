#import logging
#import logger as HxLogger

# HAL
from hmx.i2c import I2cMaster

# Himax utilities
from hmx.hmx_utils import hx_crc16_ccitt, dump_bytes, byte2str
from enum import Enum, unique
from time import sleep

@unique
class HmxAppCommands(Enum):
    OTA_IntoUpgrade  = bytearray(b'\x50\x08\x00\x00') # \x07 for WE1; \x08 for WE2
    PMU_TimerWake  = bytearray(b'\x81\x00\x00\x00')
    PMU_CDMWake  = bytearray(b'\x81\x01\x00\x00')
    SetHM0360_AETarget_Dark = bytearray(b'\x20\x00\x03\x00\x20\x34\x30')
    SetHM0360_AETarget_Def = bytearray(b'\x20\x00\x03\x00\x20\x34\x50')
    SetHM0360_AETarget_Bright = bytearray(b'\x20\x00\x03\x00\x20\x34\x80') # SensorRegFeature(0x20), SensorRegGet(0x00), PlayloadLen(3), SensorRegAddress(0x2034), Value
    GetHM0360_AETarget = bytearray(b'\x20\x01\x02\x00\x20\x34') # SensorRegFeature(0x20), SensorRegGet(0x01), PlayloadLen(2), SensorRegAddress(0x2034)
    CSTM_ChangeResolution = bytearray(b'\x81\x00\x01\x00\x00') # Cstm Feature(0x81), Cstm Cmd (0x00), PayloadLen(1), Resolution
    CSTM_ChangeFPS = bytearray(b'\x81\x01\x01\x00\x00') # Cstm Feature(0x81), Cstm Cmd (0x01), PayloadLen(1), fps 
    CSTM_ExecuteModel = bytearray(b'\x81\x02\x01\x00\x00') # Cstm Feature(0x81), Cstm Cmd (0x02), PayloadLen(1), enable 
    CSTM_SaveMode = bytearray(b'\x81\x03\x01\x00\x00') # Cstm Feature(0x81), Cstm Cmd (0x03), PayloadLen(1), savemode 
# Set Logger
#Log = logging.getLogger(HxLogger.I2C_CMD)

class HmxI2cCmd():
    def __init__(self):
        self.i2c = I2cMaster(400)

    def close(self):
        self.i2c.close()

    def IntoUpgrade(self):
        # Prepare data to write.
        data = HmxAppCommands.OTA_IntoUpgrade.value
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)

    def EnterPMU_Timer(self):
        # Prepare data to write.
        data = HmxAppCommands.PMU_TimerWake.value
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)

    def EnterPMU_CDMWake(self):
        # Prepare data to write.
        data = HmxAppCommands.PMU_CDMWake.value
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)

    def SensorReg_Set(self):
        # Prepare data to write.
        # data = HmxAppCommands.SetHM0360_AETarget_Dark.value
        # data = HmxAppCommands.SetHM0360_AETarget_Def.value
        data = HmxAppCommands.SetHM0360_AETarget_Bright.value
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)

    def SensorReg_Get(self):
        # Prepare data to write.
        data = HmxAppCommands.GetHM0360_AETarget.value

        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)

        sleep(1)

        # I2C Master Read the feedback data from 0x62
        sen_reg_read_data = self.i2c.read(0x62, 5)
        # sen_reg_read_data = 0x20, 0x00, 0x01, 0x00, value
        print('sen_reg_read_data[0] = ', byte2str(sen_reg_read_data[0]))
        print('sen_reg_read_data[1] = ', byte2str(sen_reg_read_data[1]))
        print('sen_reg_read_data[2] = ', byte2str(sen_reg_read_data[2]))
        print('sen_reg_read_data[3] = ', byte2str(sen_reg_read_data[3]))
        print('sen_reg_read_data[4] = ', byte2str(sen_reg_read_data[4]))

    def ChangeResolution(self, resolution):
        # Prepare data to write.
        data = HmxAppCommands.CSTM_ChangeResolution.value
        data[4] = resolution
        if (len(data)> 5):
            data = data[:5]
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)


    def ChangeFPS(self, fps):
        # Prepare data to write.
        data = HmxAppCommands.CSTM_ChangeFPS.value
        data[4] = fps
        if (len(data)> 5):
            data = data[:5]
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)
    def ExecuteModel(self, enable):
        # Prepare data to write.
        data = HmxAppCommands.CSTM_ExecuteModel.value
        data[4] = enable
        if (len(data)> 5):
            data = data[:5]
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)

    def SaveMode(self, savemode):
        # Prepare data to write.
        data = HmxAppCommands.CSTM_SaveMode.value
        data[4] = savemode
        if (len(data)> 5):
            data = data[:5]
        # append crc16
        crc = hx_crc16_ccitt(data)
        crc_bytes = crc.to_bytes(2, byteorder='big')
        data.extend(crc_bytes)
        dump_bytes(data, 'i2c write to 0x62: ')

        # I2C Master Write data to dev_id 0x62.
        self.i2c.write(0x62, data)



def ActionCommandNoWait(cmd):
    i2c_cmd = HmxI2cCmd()    
    match cmd:
        case "1":   # Change Frame Rate
            i2c_cmd.ChangeFPS(1)
        case "2":   # Change Frame Rate
            i2c_cmd.ChangeFPS(5)
        case "3":   # Change Resolution
            i2c_cmd.ChangeResolution(VGA_RES)       
        case "4":   # Change Resolution
            i2c_cmd.ChangeResolution(QVGA_RES)       
        case "5":   # Change AI Execute Mode
            i2c_cmd.ExecuteModel(1)       
        case "6":   # Change AI Execute Mode
            i2c_cmd.ExecuteModel(0)       
        case "7":   # REC_SAVE Mode
            i2c_cmd.SaveMode(1)       
        case "8":   # REC_RECALL Mode
            i2c_cmd.SaveMode(2)       
    i2c_cmd.close()

def show_menu():
    print("Slave I2C command")
    print("1. Change Frame Rate")
    print("2. Change Resolution")
    print("3. Change AI Execute Mode")
    print("4. Change Save Image Mode")
    print("Q. Quit")
    cmd = input("Choose command id ?").upper()
    return cmd

def ActionCommand(cmd):
    i2c_cmd = HmxI2cCmd()   
    # sleep(3) 
    match cmd:
        case "1":   # Change Frame Rate
            fps = int(input("Frame Rate ?"))
            i2c_cmd.ChangeFPS(fps)
        case "2":   # Change Resolution
            resolution = input("1.VGA or 2.QVGA")
            match resolution:
                case "1":
                    i2c_cmd.ChangeResolution(VGA_RES)       
                case "2":
                    i2c_cmd.ChangeResolution(QVGA_RES)       
        case "3":   # Change AI Execute Mode
            ai_mode = input("1.Run or 2.Stop")
            match ai_mode:
                case "1":
                    i2c_cmd.ExecuteModel(1)       
                case "2":
                    i2c_cmd.ExecuteModel(0)       
        case "4":   # Change Save Image Mode
            save_mode = input("1.Save or 2.Retrieve")
            match save_mode:
                case "1":   # REC_SAVE
                    i2c_cmd.SaveMode(1)       
                case "2":   # REC_RECALL
                    i2c_cmd.SaveMode(2)       
    sleep(1)
    i2c_cmd.close()

VGA_RES = 0x55
QVGA_RES = 0xAA
def ProcessCommander(key=None):
    # i2c_cmd = HmxI2cCmd(devhnd)
    #i2c_cmd.IntoUpgrade()
    #i2c_cmd.EnterPMU_Timer()
    #i2c_cmd.EnterPMU_CDMWake()
    # i2c_cmd.SensorReg_Set()
    # sleep(3)
    # i2c_cmd.SensorReg_Get()
    # i2c_cmd.ChangeFPS(10)
    # counter = 0
    # i2c_cmd.ExecuteModel(0) 
    # resolution = VGA_RES
    # i2c_cmd.ChangeResolution(resolution)
    # while 1:
    #     if counter < 10:
    #         counter = counter + 1
    #     else:
    #         counter  = 0
    #         if resolution == VGA_RES:
    #             resolution = QVGA_RES
    #             fps = 5
    #         else:
    #             resolution = VGA_RES
    #             fps = 1
    #         i2c_cmd.ChangeResolution(resolution)
    #         sleep(3)
    #         i2c_cmd.ChangeFPS(fps)
    #     sleep(1)
    if key != None:
        if key != -1:
            ActionCommandNoWait(chr(key & 0xFF))
    else:
        cmd = key
        while(cmd !="Q"):
            cmd = show_menu().upper()
            ActionCommand(cmd)



if __name__ == '__main__':
    ProcessCommander(None)
