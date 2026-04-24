
from hmx.hmx_spi_slave_commands import HmxSpiSlaveCommand

from hmx.hmx_meta_data_format import *
import hmx.logger as HxLogger

from time import sleep
from datetime import datetime
import numpy as np
import time
import cv2
import logging

# Set Logger
Log = logging.getLogger(HxLogger.MAIN_SCRIPT)


if __name__ == '__main__':
    HxLogger.setup()
    HxLogger.addStdOut()

    # Start to use SPI Slave Command.
    intf_cmd = HmxSpiSlaveCommand(get_meta=False, get_jpeg=False, get_raw=True)

    RawFrame = None

    while True:
        # Get Raw
        RawFrame = intf_cmd.GetRaw(timeout=1)

        if RawFrame:
            img_str = RawFrame
            nparr = np.frombuffer(img_str, np.uint8)
            nparr.shape = (480, 640) # For HM0360, 640x480, Mono
            img = cv2.cvtColor(nparr, cv2.COLOR_GRAY2RGB)
            # show image in windows
            cv2.imshow('frame', img)
            cv2.imwrite('raw_output.jpg', img)
            print(">>>>>>>>>>>>>>>>>>")
            print(img_str[79360:80000])
            # for i in range (0, 480):
            #     print("line ", i)
            #     for j in range (0, 4):
            #         print(nparr[i, (j*40 + 0)], nparr[i, (j*40 + 1)], nparr[i, (j*40 + 2)], nparr[i, (j*40 + 3)], 
            #         nparr[i, (j*40 + 4)], nparr[i, (j*40 + 5)], nparr[i, (j*40 + 6)], nparr[i, (j*40 + 7)],   
            #         nparr[i, (j*40 + 8)], nparr[i, (j*40 + 9)], nparr[i, (j*40 + 10)], nparr[i, (j*40 + 11)],
            #         nparr[i, (j*40 + 12)], nparr[i, (j*40 + 13)], nparr[i, (j*40 + 14)], nparr[i, (j*40 + 15)],
            #         nparr[i, (j*40 + 16)], nparr[i, (j*40 + 17)], nparr[i, (j*40 + 18)], nparr[i, (j*40 + 19)]
            #         )
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cv2.destroyAllWindows()

    # Terminate the SPI Slave Commands.
    intf_cmd.Terminate()