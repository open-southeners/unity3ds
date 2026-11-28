ifeq ($(strip $(DEVKITARM)),)
$(error Run through the SDK package native build helper)
endif
include $(DEVKITARM)/3ds_rules
CTRULIB := $(DEVKITPRO)/libctru
CONFIGURATION ?= Debug
OPT := $(if $(filter Debug,$(CONFIGURATION)),-Og,-O2)
ARCH := -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft
CXXFLAGS := $(ARCH) -std=gnu++17 $(OPT) -g -Wall -Wextra -Werror -fno-rtti -fno-exceptions -I$(CTRULIB)/include -I.
LDFLAGS := $(ARCH) -specs=3dsx.specs -g -Wl,-Map,sample.map
.DEFAULT_GOAL := sample.3dsx
.DELETE_ON_ERROR:
.SECONDARY:
vshader.shbin: vshader.v.pica
	picasso -o $@ $<
vshader.shbin.o vshader_shbin.h: vshader.shbin
	bin2s -a 4 -H vshader_shbin.h $< | $(CC) $(ARCH) -x assembler-with-cpp -c - -o vshader.shbin.o
main.o: main.cpp content.h vshader_shbin.h
	$(CXX) $(CXXFLAGS) -c $< -o $@
sample.elf: main.o vshader.shbin.o
	$(CXX) $(LDFLAGS) $^ -L$(CTRULIB)/lib -lcitro3d -lctru -lm -o $@
sample.smdh: Makefile
	smdhtool --create "Native Prefab Sample" "Unity prefab to native 3DS" "Open Southeners" $(CTRULIB)/default_icon.png $@
sample.3dsx: sample.elf sample.smdh romfs/source-id.txt
	3dsxtool $< $@ --smdh=sample.smdh --romfs=romfs
