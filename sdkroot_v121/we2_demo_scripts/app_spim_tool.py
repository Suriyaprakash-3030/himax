
from hmx.hmx_spi_master_commands import HmxSpiMasterCommand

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

def SaveFile(data, filename):
    # save bytearray to a file.
    f = open(filename, 'wb')
    f.write(data)
    f.close()

if __name__ == '__main__':
    HxLogger.setup()
    HxLogger.addStdOut()

    # Start to use SPI Slave Command.
    intf_cmd = HmxSpiMasterCommand(get_meta=True, get_jpeg=True)

    MetaData = None
    JpegFrame = None

    sn = 0
    # filename_meta = 'tmp.meta'
    # filename_jpg = 'tmp.jpg'
    # filename_result_jpg = 'tmp_result.jpg'
    filename_meta = './we2_demo_scripts/captured/tmp.meta'
    filename_jpg = './we2_demo_scripts/captured/tmp.jpg'
    filename_result_jpg = './we2_demo_scripts/captured/tmp_result.jpg'

    while True:
        sn += 1
        # Get Metadata.
        MetaData = intf_cmd.GetMetaData(timeout=1)
        if MetaData:
            detected_info = GetDetectInfo(MetaData)
            printDetInfo(detected_info)
            bbox_num = detected_info['bd_num_of_detection']
            #print('bbox_num = %d' % bbox_num)
            car_bboxes = detected_info['fd_infos']
            # sn for write file
            #sn = detected_info['sn']
            filename_meta = './we2_demo_scripts/captured/' + str(sn).zfill(8) + '.meta'
            SaveFile(MetaData, filename_meta)

        # Get JPEG.
        JpegFrame = intf_cmd.GetJpeg(timeout=1)
        if JpegFrame:
            img_str = JpegFrame
            nparr = np.frombuffer(img_str, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            # The Info from Metadata.
            if MetaData:
                cv2.putText(img, str(bbox_num), (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
                cv2.putText(img, str(sn), (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
                # draw car bboxex.
                for car_bbox in car_bboxes:
                    print(car_bbox)
                    car_x = car_bbox['minx']
                    car_y = car_bbox['miny']
                    car_width = car_bbox['width']
                    car_height = car_bbox['height']
                    car_score = car_bbox['score']
                    car_position_str = '(' + str(car_x) + ',' + str(car_y) + ')'
                    cv2.rectangle(img, (car_x, car_y), (car_x + car_width, car_y + car_height), (255, 255, 0), 1)
                    cv2.putText(img, car_position_str, (car_x, car_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)
                    # id
                    car_id = car_bbox['id']
                    car_id_str = 'id = ' + str(car_id)
                    cv2.putText(img, car_id_str, (car_x+5, car_y+10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
                    # score
                    car_score = car_bbox['score']
                    car_score_str = 'score = ' + str(car_score)
                    cv2.putText(img, car_score_str, (car_x+5, car_y+25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
                    # age
                    car_age = car_bbox['age']
                    car_age_str = 'age = ' + str(car_age)
                    cv2.putText(img, car_age_str, (car_x+5, car_y+40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
            # show image in windows
            cv2.imshow('frame', img)
            filename_jpg = './we2_demo_scripts/captured/' + str(sn).zfill(8) + '.jpg'
            filename_result_jpg = './we2_demo_scripts/captured/' + str(sn).zfill(8) + '_result.jpg'
            SaveFile(JpegFrame, filename_jpg)
            cv2.imwrite(filename_result_jpg, img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cv2.destroyAllWindows()

    # Terminate the SPI Slave Commands.
    intf_cmd.Terminate()