from hmx_utils import dump_bytes
import struct
from ctypes import *

# Max number of tracking targets
MAX_BBOX = 10


class struct_BBOX(BigEndianStructure):
    _pack_ = 1
    _fields_ = [('minx',         c_int),
                ('miny',         c_int),
                ('maxx',         c_int),
                ('maxy',         c_int),
                ('width',        c_int),
                ('height',       c_int),
                ('score',        c_int),
                ('id',           c_int),
                ('age',          c_int),
                ('dist',         c_float),
                ('entering',     c_int),
                ('leaving',      c_int),
                ('existing',     c_int),
                ('entering_cnt', c_int),
                ('leaving_cnt',  c_int),
                ('existing_cnt', c_int)
                ]

class struct_ALGO_RES(Structure):
    _pack_ = 1
    _fields_ = [('frame_idx',             c_int),
                ('det_bbox_num',          c_int),
                ('det_bbox',              struct_BBOX * MAX_BBOX),
                ('trk_bbox_num',          c_int),
                ('trk_bbox',              struct_BBOX * MAX_BBOX),
                ('grid_front_left',       struct_BBOX),
                ('grid_front_right',      struct_BBOX),
                ('grid_back_left',        struct_BBOX),
                ('grid_back_right',       struct_BBOX),
                ('entering',              c_int),
                ('leaving',               c_int),
                ('existing',              c_int),
                ('parking_grid_track_ID', c_int),
                ('lock_down_status',      c_int),
                ('lock_down_track_id',    c_int),
                ('crc',                   c_ushort),
                ('reserved',              c_ushort),
                ]

def GetParkingDetectInfo(metadata):

    # Frame index
    FRAME_IDX_OFFSET = struct_ALGO_RES.frame_idx.offset
    print('FRAME_IDX_OFFSET =', FRAME_IDX_OFFSET)
    frame_idx = int.from_bytes(metadata[FRAME_IDX_OFFSET:FRAME_IDX_OFFSET+4], byteorder='little')
    print('frame_idx = %d' % frame_idx)

    # Detection bbox number
    DET_BBOX_NUM_OFFSET = struct_ALGO_RES.det_bbox_num.offset
    print('DET_BBOX_NUM_OFFSET =', DET_BBOX_NUM_OFFSET)
    det_bbox_num = int.from_bytes(metadata[DET_BBOX_NUM_OFFSET:DET_BBOX_NUM_OFFSET+4], byteorder='little')
    print('det_bbox_num = %d' % det_bbox_num)

    # Detection bbox
    DET_BBOXES_OFFSET = struct_ALGO_RES.det_bbox.offset
    print('DET_BBOXES_OFFSET =', DET_BBOXES_OFFSET)

    DET_BBOX_SIZE = int(struct_ALGO_RES.det_bbox.size / MAX_BBOX)
    print('DET_BBOX_SIZE =', DET_BBOX_SIZE)

    # Tracking bbox number
    TRK_BBOX_NUM_OFFSET = struct_ALGO_RES.trk_bbox_num.offset
    print('TRK_BBOX_NUM_OFFSET =', TRK_BBOX_NUM_OFFSET)
    trk_bbox_num = int.from_bytes(metadata[TRK_BBOX_NUM_OFFSET:TRK_BBOX_NUM_OFFSET+4], byteorder='little')
    print('trk_bbox_num = %d' % trk_bbox_num)

    # Tracking bbox
    TRK_BBOXES_OFFSET = struct_ALGO_RES.trk_bbox.offset
    print('TRK_BBOXES_OFFSET =', TRK_BBOXES_OFFSET)

    TRK_BBOX_SIZE = int(struct_ALGO_RES.trk_bbox.size / MAX_BBOX)
    print('TRK_BBOX_SIZE =', TRK_BBOX_SIZE)

    # Grid front left
    GRID_FRONT_LEFT_OFFSET = struct_ALGO_RES.grid_front_left.offset
    print('GRID_FRONT_LEFT_OFFSET =', GRID_FRONT_LEFT_OFFSET)

    GRID_FRONT_LEFT_SIZE = int(struct_ALGO_RES.grid_front_left.size)
    print('GRID_FRONT_LEFT_SIZE =', GRID_FRONT_LEFT_SIZE)

    # Grid front right
    GRID_FRONT_RIGHT_OFFSET = struct_ALGO_RES.grid_front_right.offset
    print('GRID_FRONT_RIGHT_OFFSET =', GRID_FRONT_RIGHT_OFFSET)

    GRID_FRONT_RIGHT_SIZE = int(struct_ALGO_RES.grid_front_right.size)
    print('GRID_FRONT_RIGHT_SIZE =', GRID_FRONT_RIGHT_SIZE)

    # Grid back left
    GRID_BACK_LEFT_OFFSET = struct_ALGO_RES.grid_back_left.offset
    print('GRID_BACK_LEFT_OFFSET =', GRID_BACK_LEFT_OFFSET)

    GRID_BACK_LEFT_SIZE = int(struct_ALGO_RES.grid_back_left.size)
    print('GRID_BACK_LEFT_SIZE =', GRID_BACK_LEFT_SIZE)

    # Grid back right
    GRID_BACK_RIGHT_OFFSET = struct_ALGO_RES.grid_back_right.offset
    print('GRID_BACK_RIGHT_OFFSET =', GRID_BACK_RIGHT_OFFSET)

    GRID_BACK_LEFT_SIZE = int(struct_ALGO_RES.grid_back_left.size)
    print('GRID_BACK_LEFT_SIZE =', GRID_BACK_LEFT_SIZE)

    # Entering
    ENTERING_OFFSET = struct_ALGO_RES.entering.offset
    entering = int.from_bytes(metadata[ENTERING_OFFSET:ENTERING_OFFSET+4], byteorder='little')
    print('entering =', entering)

    # Leaving
    LEAVING_OFFSET = struct_ALGO_RES.leaving.offset
    leaving = int.from_bytes(metadata[LEAVING_OFFSET:LEAVING_OFFSET+4], byteorder='little')
    print('leaving =', leaving)

    # Existing
    EXISTING_OFFSET = struct_ALGO_RES.existing.offset
    existing = int.from_bytes(metadata[EXISTING_OFFSET:EXISTING_OFFSET+4], byteorder='little')
    print('existing =', existing)

    # Parking grid track id
    PARKING_GRID_TRACK_ID_OFFSET = struct_ALGO_RES.parking_grid_track_ID.offset
    parking_grid_track_ID = int.from_bytes(metadata[PARKING_GRID_TRACK_ID_OFFSET:PARKING_GRID_TRACK_ID_OFFSET+4], byteorder='little')
    print('parking_grid_track_ID =', parking_grid_track_ID)

    # Lock_down_status
    LOCKDOWN_STATUS_OFFSET = struct_ALGO_RES.lock_down_status.offset
    lock_down_status = int.from_bytes(metadata[LOCKDOWN_STATUS_OFFSET:LOCKDOWN_STATUS_OFFSET+4], byteorder='little')
    print('lock_down_status =', lock_down_status)

    # Lock_down_track_id
    LOCKDOWN_TRACK_ID_OFFSET = struct_ALGO_RES.lock_down_track_id.offset
    lock_down_track_id = int.from_bytes(metadata[LOCKDOWN_TRACK_ID_OFFSET:LOCKDOWN_TRACK_ID_OFFSET+4], byteorder='little')
    print('lock_down_track_id =', lock_down_track_id)

    # crc
    CRC_OFFSET = struct_ALGO_RES.crc.offset
    crc = int.from_bytes(metadata[CRC_OFFSET:CRC_OFFSET+4], byteorder='little')
    print('crc =', hex(crc))

    # DET BBOX Info
    det_bboxes = []
    for i in range(det_bbox_num):
        det_bbox_offset = DET_BBOXES_OFFSET + DET_BBOX_SIZE * i
        print('det_bbox_offset = %d' % det_bbox_offset)
        
        # minx
        minx_offset = det_bbox_offset + struct_BBOX.minx.offset
        minx = int.from_bytes(metadata[minx_offset : minx_offset+4], byteorder='little', signed=True)
        print('minx =', minx)

        # miny
        miny_offset = det_bbox_offset + struct_BBOX.miny.offset
        miny = int.from_bytes(metadata[miny_offset : miny_offset+4], byteorder='little', signed=True)
        print('miny =', miny)

        # maxx
        maxx_offset = det_bbox_offset + struct_BBOX.maxx.offset
        maxx = int.from_bytes(metadata[maxx_offset : maxx_offset+4], byteorder='little', signed=True)
        print('maxx =', maxx)

        # maxy
        maxy_offset = det_bbox_offset + struct_BBOX.maxy.offset
        maxy = int.from_bytes(metadata[maxy_offset : maxy_offset+4], byteorder='little', signed=True)
        print('maxy =', maxy)

        # width
        width_offset = det_bbox_offset + struct_BBOX.width.offset
        width = int.from_bytes(metadata[width_offset : width_offset+4], byteorder='little', signed=True)
        print('width =', width)

        # height
        height_offset = det_bbox_offset + struct_BBOX.height.offset
        height = int.from_bytes(metadata[height_offset : height_offset+4], byteorder='little', signed=True)
        print('height =', height)

        # score
        score_offset = det_bbox_offset + struct_BBOX.score.offset
        score = int.from_bytes(metadata[score_offset : score_offset+4], byteorder='little', signed=True)
        print('score =', score)

        det_bbox = {'minx':minx, 'miny':miny, 'width':width, 'height':height, 'score':score}
        det_bboxes.append(det_bbox)

    detInfo = {'det_bbox_num':det_bbox_num, 'det_bboxes':det_bboxes, \
               'frame_idx':frame_idx, 'entering':entering, 'leaving':leaving, \
                'existing':existing, 'parking_grid_track_ID':parking_grid_track_ID \
                    'lock_down_status':lock_down_status, 'lock_down_track_id':lock_down_track_id \
                       'crc':crc}



    # TRK BBOX Info
    trk_bboxes = []
    for i in range(trk_bbox_num):
        trk_bbox_offset = TRK_BBOXES_OFFSET + TRK_BBOX_SIZE * i
        print('trk_bbox_offset = %d' % trk_bbox_offset)
        
        # minx
        minx_offset = trk_bbox_offset + struct_BBOX.minx.offset
        minx = int.from_bytes(metadata[minx_offset : minx_offset+4], byteorder='little', signed=True)
        print('minx =', minx)

        # miny
        miny_offset = trk_bbox_offset + struct_BBOX.miny.offset
        miny = int.from_bytes(metadata[miny_offset : miny_offset+4], byteorder='little', signed=True)
        print('miny =', miny)

        # maxx
        maxx_offset = trk_bbox_offset + struct_BBOX.maxx.offset
        maxx = int.from_bytes(metadata[maxx_offset : maxx_offset+4], byteorder='little', signed=True)
        print('maxx =', maxx)

        # maxy
        maxy_offset = trk_bbox_offset + struct_BBOX.maxy.offset
        maxy = int.from_bytes(metadata[maxy_offset : maxy_offset+4], byteorder='little', signed=True)
        print('maxy =', maxy)

        # width
        width_offset = trk_bbox_offset + struct_BBOX.width.offset
        width = int.from_bytes(metadata[width_offset : width_offset+4], byteorder='little', signed=True)
        print('width =', width)

        # height
        height_offset = trk_bbox_offset + struct_BBOX.height.offset
        height = int.from_bytes(metadata[height_offset : height_offset+4], byteorder='little', signed=True)
        print('height =', height)

        # score
        score_offset = trk_bbox_offset + struct_BBOX.score.offset
        score = int.from_bytes(metadata[score_offset : score_offset+4], byteorder='little', signed=True)
        print('score =', score)

        # id
        id_offset = trk_bbox_offset + struct_BBOX.id.offset
        id = int.from_bytes(metadata[id_offset : id_offset+4], byteorder='little', signed=True)
        print('id =', id)

        # age
        age_offset = trk_bbox_offset + struct_BBOX.age.offset
        age = int.from_bytes(metadata[age_offset : age_offset+4], byteorder='little', signed=True)
        print('age =', age)

        # dist
        dist_offset = trk_bbox_offset + struct_BBOX.dist.offset
        dist = struct.unpack('f', metadata[dist_offset : dist_offset+4])
        print('dist =', dist)

        # entering
        entering_offset = trk_bbox_offset + struct_BBOX.entering.offset
        entering = int.from_bytes(metadata[entering_offset : entering_offset+4], byteorder='little', signed=True)
        print('entering =', entering)

        # leaving
        leaving_offset = trk_bbox_offset + struct_BBOX.leaving.offset
        leaving = int.from_bytes(metadata[leaving_offset : leaving_offset+4], byteorder='little', signed=True)
        print('leaving =', leaving)

        # existing
        existing_offset = trk_bbox_offset + struct_BBOX.existing.offset
        existing = int.from_bytes(metadata[existing_offset : existing_offset+4], byteorder='little', signed=True)
        print('existing =', existing)

        # entering_cnt
        entering_cnt_offset = trk_bbox_offset + struct_BBOX.entering_cnt.offset
        entering_cnt = int.from_bytes(metadata[entering_cnt_offset : entering_cnt_offset+4], byteorder='little', signed=True)
        print('entering_cnt =', entering_cnt)

        # leaving_cnt
        leaving_cnt_offset = trk_bbox_offset + struct_BBOX.leaving_cnt.offset
        leaving_cnt = int.from_bytes(metadata[leaving_cnt_offset : leaving_cnt_offset+4], byteorder='little', signed=True)
        print('leaving_cnt =', leaving_cnt)

        # existing_cnt
        existing_cnt_offset = trk_bbox_offset + struct_BBOX.existing_cnt.offset
        existing_cnt = int.from_bytes(metadata[existing_cnt_offset : existing_cnt_offset+4], byteorder='little', signed=True)
        print('existing_cnt =', existing_cnt)

        trk_bbox = {'minx':minx, 'miny':miny, 'width':width, 'height':height, 'score':score, 'id':id, 'age':age, 'dist':dist, 'entering':entering, 'leaving':leaving, 'existing':existing, 'entering_cnt':entering_cnt, 'leaving_cnt':leaving_cnt, 'existing_cnt':existing_cnt}
        trk_bboxes.append(trk_bbox)

    trkInfo = {'trk_bbox_num':trk_bbox_num, 'trk_bboxes':trk_bboxes}

    return detInfo, trkInfo

def printParkingDetectInfoInfo(detInfo):
    print('\n')
    print('trk_bbox_num =', detInfo['trk_bbox_num'])
    for trk_bbox in detInfo['trk_bboxes']:
        print('minx =', trk_bbox['minx'])
        print('miny =', trk_bbox['miny'])
        print('width =', trk_bbox['width'])
        print('height =', trk_bbox['height'])
        print('score =', trk_bbox['score'])
        print('id =', trk_bbox['id'])
        print('age =', trk_bbox['age'])
        print('dist =', trk_bbox['dist'])
        print('entering =', trk_bbox['entering'])
        print('leaving =', trk_bbox['leaving'])
        print('existing =', trk_bbox['existing'])
        print('entering_cnt =', trk_bbox['entering_cnt'])
        print('leaving_cnt =', trk_bbox['leaving_cnt'])
        print('existing_cnt =', trk_bbox['existing_cnt'])

def test_GetDetectBoxes():
    #file = open('./parking_meta.meta', 'rb')
    #file = open('./metadata_result_58_20231115_162259.bin', 'rb')
    file = open('./output.bin', 'rb')
    metadata = bytearray(file.read())
    print(len(metadata))
    dump_bytes(metadata)
    file.close()

    trk_info = GetParkingDetectInfo(metadata)
    printParkingDetectInfoInfo(trk_info)

if __name__ == '__main__':
    #test_algo_result()
    test_GetDetectBoxes()