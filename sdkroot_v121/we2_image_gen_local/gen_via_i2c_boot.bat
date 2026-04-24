@echo off
if "%1%" equ "case1" ( 
	if "%2%" equ "blp" ( 
		@echo "gen project_case1_blp_via_i2c_boot.json"
		copy via_i2c_boot\project_case1_blp_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case1_secboot_blp.json input_case1_secboot\json\partition_case1_secboot_blp.json
	) else if "%2%" equ "blw" ( 
		@echo "gen project_case1_blw_via_i2c_boot.json"
		copy via_i2c_boot\project_case1_blw_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case1_secboot_blw.json input_case1_secboot\json\partition_case1_secboot_blw.json
	)
) else if "%1%" equ "case2" ( 
	if "%2%" equ "blp" ( 
		@echo "gen project_case2_blp_via_i2c_boot.json"
		copy via_i2c_boot\project_case2_blp_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case2_secboot_blp.json input_case2_secboot\json\partition_case2_secboot_blp.json
	) else if "%2%" equ "blw" ( 
		@echo "gen project_case2_blw_via_i2c_boot.json"
		copy via_i2c_boot\project_case2_blw_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case2_secboot_blp.json input_case2_secboot\json\partition_case2_secboot_blw.json
	)
) else if "%1%" equ "case3" ( 
	if "%2%" equ "blp" ( 
		@echo "gen project_case3_blp_via_i2c_boot.json"
		copy via_i2c_boot\project_case3_blp_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case3_secboot_blp.json input_case3_secboot\json\partition_case3_secboot_blp.json
	) else if "%2%" equ "blw" ( 
		@echo "gen project_case3_blw_via_i2c_boot.json"
		copy via_i2c_boot\project_case3_blw_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case3_secboot_blp.json input_case3_secboot\json\partition_case3_secboot_blw.json
	)
) else if "%1%" equ "case4" ( 
	if "%2%" equ "blp" ( 
		@echo "gen project_case4_blp_via_i2c_boot.json"
		copy via_i2c_boot\project_case4_blp_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case4_secboot_blp.json input_case4_secboot\json\partition_case4_secboot_blp.json
	) else if "%2%" equ "blw" ( 
		@echo "gen project_case4_blw_via_i2c_boot.json"
		copy via_i2c_boot\project_case4_blw_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case4_secboot_blp.json input_case4_secboot\json\partition_case4_secboot_blw.json
	)
) else if "%1%" equ "case5" ( 
	if "%2%" equ "blp" ( 
		@echo "gen project_case5_blp_via_i2c_boot.json"
		copy via_i2c_boot\project_case5_blp_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case5_secboot_blp.json input_case5_secboot\json\partition_case5_secboot_blp.json
	) else if "%2%" equ "blw" ( 
		@echo "gen project_case5_blw_via_i2c_boot.json"
		copy via_i2c_boot\project_case5_blw_via_i2c_boot.json project_via_i2c_boot.json
		copy via_i2c_boot\partition_case5_secboot_blp.json input_case5_secboot\json\partition_case5_secboot_blw.json
	)
) else (
    @echo "please input <gen_via_i2c_boot.bat case1 blp> "
	pause
)

we2_local_image_gen.exe project_via_i2c_boot.json
pause
