#!/bin/bash
if [[ "$1" == "case1" && "$2" == "blp" ]]; then
	echo "gen with project_case1_blp_via_i2c_boot.json"
	cp via_i2c_boot/project_case1_blp_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot/partition_case1_secboot_blp.json input_case1_secboot/json/partition_case1_secboot_blp.json
elif [[ "$1" == "case1" && "$2" == "blw" ]]; then
	echo "gen project_case1_blw_via_i2c_boot.json"
	cp via_i2c_boot\project_case1_blw_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case1_secboot_blw.json input_case1_secboot\json\partition_case1_secboot_blw.json
elif [[ "$1" == "case2" && "$2" == "blp" ]]; then
	echo "gen project_case2_blp_via_i2c_boot.json"
	cp via_i2c_boot\project_case2_blp_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case2_secboot_blp.json input_case2_secboot\json\partition_case2_secboot_blp.json
elif [[ "$1" == "case2" && "$2" == "blw" ]]; then
	echo "gen project_case2_blw_via_i2c_boot.json"
	cp via_i2c_boot\project_case2_blw_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case2_secboot_blw.json input_case2_secboot\json\partition_case2_secboot_blw.json
elif [[ "$1" == "case3" && "$2" == "blp" ]]; then
	echo "gen project_case3_blp_via_i2c_boot.json"
	cp via_i2c_boot\project_case3_blp_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case3_secboot_blp.json input_case3_secboot\json\partition_case3_secboot_blp.json
elif [[ "$1" == "case3" && "$2" == "blw" ]]; then
	echo "gen project_case3_blw_via_i2c_boot.json"
	cp via_i2c_boot\project_case3_blw_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case3_secboot_blw.json input_case3_secboot\json\partition_case3_secboot_blw.json
elif [[ "$1" == "case4" && "$2" == "blp" ]]; then
	echo "gen project_case4_blp_via_i2c_boot.json"
	cp via_i2c_boot\project_case4_blp_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case4_secboot_blp.json input_case4_secboot\json\partition_case4_secboot_blp.json
elif [[ "$1" == "case4" && "$2" == "blw" ]]; then
	echo "gen project_case4_blw_via_i2c_boot.json"
	cp via_i2c_boot\project_case4_blw_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case4_secboot_blw.json input_case4_secboot\json\partition_case4_secboot_blw.json
elif [[ "$1" == "case5" && "$2" == "blp" ]]; then
	echo "gen project_case5_blp_via_i2c_boot.json"
	cp via_i2c_boot\project_case5_blp_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case5_secboot_blp.json input_case5_secboot\json\partition_case5_secboot_blp.json
elif [[ "$1" == "case5" && "$2" == "blw" ]]; then
	echo "gen project_case5_blw_via_i2c_boot.json"
	cp via_i2c_boot\project_case5_blw_via_i2c_boot.json project_via_i2c_boot.json
	cp via_i2c_boot\partition_case5_secboot_blw.json input_case5_secboot\json\partition_case5_secboot_blw.json
else
    echo "please input <gen_via_i2c_boot.bat case1 blp> "
fi

./we2_local_image_gen project_via_i2c_boot.json