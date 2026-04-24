
from hmx.hmx_spi_master_commands import HmxSpiMasterCommand

from hmx.hmx_meta_data_format import *
import hmx.logger as HxLogger

from time import sleep
from datetime import datetime
import numpy as np
import time
import cv2
import logging
import keyboard
import os
import openpyxl
import app_i2c_cmd as i2c_cmd

from app_i2c_cmd import HmxI2cCmd

# Set Logger
Log = logging.getLogger(HxLogger.MAIN_SCRIPT)

def SaveFile(data, filename):
    # save bytearray to a file.
    f = open(filename, 'wb')
    f.write(data)
    f.close()

from PIL import Image

from PIL import Image

def check_jpeg(file_path):
    try:
        img = Image.open(file_path)
        img.verify()  # 验证文件格式是否正确
        print(f"File {file_path} is valid.")
    except (IOError, SyntaxError) as e:
        print(f"File {file_path} is corrupt: {e}")
        # 尝试使用图像编辑工具修复损坏的JPEG文件
        try:
            img = Image.open(file_path)
            img.save('fixed_' + file_path)  # 保存为新文件名
            print("Fixed image saved as fixed_" + file_path)
        except Exception as e:
            print(f"Failed to fix the image: {e}")



if __name__ == '__main__':
    HxLogger.setup()
    HxLogger.addStdOut()

    wb = openpyxl.Workbook()
    wb.save('./we2_demo_scripts/captured/spi_log.xlsx')
    s1 = wb['Sheet']
    s1['A1'].value = 'Frame No.'
    s1['B1'].value = 'Time'
    s1['C1'].value = 'Frame Type'
    s1['D1'].value = 'Payload'
    s1.column_dimensions['A'].width = 10
    s1.column_dimensions['B'].width = 10
    s1.column_dimensions['C'].width = 16
    s1.column_dimensions['D'].width = 160

    # Start to use SPI Slave Command.
    intf_cmd = HmxSpiMasterCommand(get_meta=True, get_jpeg=True, get_raw=False)

    MetaData = None
    JpegFrame = None
    sn = 0
 
    while True:
        sn += 1
        # Get JPEG.
        JpegFrame = intf_cmd.GetJpeg(timeout=1)
 
        # Get Metadata.
        MetaData = intf_cmd.GetMetaData(timeout=1)

        if MetaData:
            # Log.debug('Meta Data : %d : %d\n' %(sn, len(MetaData)))
            detected_info = GetDetectInfo(MetaData)
            bd_infos = detected_info['bd_infos']
            bd_num_of_detection = detected_info['bd_num_of_detection']
            print('bd_num_of_detection = %d' % bd_num_of_detection)
            fd_infos = detected_info['fd_infos']
            fd_num_of_detection = detected_info['fd_num_of_detection']
            print('fd_num_of_detection = %d' % fd_num_of_detection)

            s1['A%d'%(sn*2+1)].value = sn
            s1['B%d'%(sn*2+1)].value = time.strftime('%H:%M:%S',time.localtime(time.time()))
            s1['C%d'%(sn*2+1)].value = 'META :'+str(len(MetaData))
            s1['D%d'%(sn*2+1)].value = ' '.join('{:02X}'.format(x) for x in MetaData)
            # Log.debug(s1['C%d'%(sn*2+1)].value)

        if JpegFrame:
            # Log.debug('JPEG Frame : %d : %d\n' %(sn, len(JpegFrame)))
            img_str = JpegFrame
            nparr = np.frombuffer(img_str, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            # img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
            # filename_jpg = './we2_demo_scripts/captured/' + str(sn).zfill(8) + '.jpg'

            s1['A%d'%(sn*2)].value = sn
            # s1['A%d'%(sn*2)].value = time.strftime('%Y/%m/%d %H:%M:%S',time.localtime(time.time()))
            s1['B%d'%(sn*2)].value = time.strftime('%H:%M:%S',time.localtime(time.time()))
            s1['C%d'%(sn*2)].value = 'JPEG :'+str(len(JpegFrame))
            s1['D%d'%(sn*2)].value = ' '.join('{:02X}'.format(x) for x in JpegFrame)
            # Log.debug(s1['C%d'%(sn*2)].value)

            if MetaData:
                # draw people count.
                cv2.putText(img, str(bd_num_of_detection), (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
                # draw detected box.
                for bd_info in bd_infos:
                    print(bd_info)
                    bd_x = bd_info['x']
                    bd_y = bd_info['y']
                    bd_width = bd_info['width']
                    bd_height = bd_info['height']
                    bd_position_str = '(' + str(bd_x) + ',' + str(bd_y) + ')'
                    cv2.rectangle(img, (bd_x, bd_y), (bd_x + bd_width, bd_y + bd_height), (255, 255, 0), 1)
                    cv2.putText(img, bd_position_str, (bd_x, bd_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)
                for fd_info in fd_infos:
                    print(fd_info)
                    cv2.rectangle(img, (fd_info['x'], fd_info['y']), (fd_info['x']+fd_info['width'], fd_info['y']+fd_info['height']), (0, 255, 255), 1)
                    yaw = fd_info['yaw']
                    pitch = fd_info['pitch']
                    if ((yaw != 0) or (pitch != 0)):
                        face_pose_str = '(' + str(yaw) + ', ' + str(pitch) +')'
                        cv2.putText(img, face_pose_str, (fd_info['x']+2, fd_info['y']+2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)
            else:
                Log.debug('JPG: No Metadata!')
            # show image in windows
            if (img.any()):
                filename_jpg = './we2_demo_scripts/captured/' + str(sn).zfill(8) + '.jpg'
                SaveFile(JpegFrame, filename_jpg)
                # check_jpeg(filename_jpg)            
                cv2.setWindowTitle('Frame', 'Frame - ' + str(sn))
                cv2.imshow('Frame', img)
                key = cv2.waitKey(1)
                if key != None:
                    if key != -1:
                        intf_cmd.Terminate()
                        i2c_cmd.ProcessCommander(key)       
                        intf_cmd = HmxSpiMasterCommand(get_meta=True, get_jpeg=True, get_raw=False)         
                elif key & 0xFF == ord('q'):
                    print("Exit.....")
                    break

        if keyboard.is_pressed('q'):
            print("Exit.....")
            break

    cv2.destroyAllWindows()

    # Terminate the SPI Slave Commands.
    intf_cmd.Terminate()

    wb.save('./we2_demo_scripts/captured/spi_log.xlsx')
