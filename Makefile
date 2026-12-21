# Needs an ARM toolchain (devkitARM or gcc-arm-none-eabi) and gbafix (devkitPro).
PREFIX ?= arm-none-eabi-
CFLAGS = -mcpu=arm7tdmi -marm -mthumb-interwork -O2 -Wall -ffreestanding -fno-builtin -nostdlib -fno-tree-loop-distribute-patterns -Isrc
all: build/empire-ants.gba
build/empire-ants.gba: src/mp.c src/chase.c src/chase_logic.h src/city.c src/extras.c src/empire.c src/empire_zone_scan.h src/battle.c src/main.c src/scout_map_axis.h src/scout_route.h src/scout_crossing.h src/scout_map_pack.h src/logo.c src/logo.h src/mission_catalog.h src/ambient_water.h src/world_variation.h src/eye_floor_baked.h src/eye_scene_motion.h src/eye_orbit.h src/terrain_food.h src/food_patch.h src/editor_nest.h src/practice_queen.h src/newgame_presets.h src/colony_foraging.h src/colony_growth.h src/map_maker.h src/eye_cull.h src/eye_recip.h src/eye_recip_table.h src/eye_projection_table.h src/art.h src/art2.h src/font8.h src/maps.h src/crt0.s gba.ld
	mkdir -p build
	$(PREFIX)gcc $(CFLAGS) -T gba.ld -Wl,--gc-sections src/crt0.s src/main.c src/logo.c -lgcc -o build/empire-ants.elf
	$(PREFIX)objcopy -O binary build/empire-ants.elf $@
	gbafix $@ -t"EMPIRE-ANTS" -cEANT
clean:
	rm -rf build


# Native host-only regression checks; no ARM SDK or emulator needed.
HOSTCC ?= cc
.PHONY: test
check-eye-floor-bake:
	mkdir -p build
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/bake_eye_floor.c -o build/bake_eye_floor
	./build/bake_eye_floor > build/eye_floor_baked.h
	cmp src/eye_floor_baked.h build/eye_floor_baked.h
.PHONY: check-eye-floor-bake

test: check-eye-floor-bake
	python3 tools/gen_eye_projection.py --check
	python3 tools/test_eye_pool_layout.py
	python3 tools/test_eye_bearing.py
	python3 tools/test_eye_footprint_dedup.py
	python3 tools/test_sparse_terrain_redraw.py
	python3 tools/test_trail_refresh.py
	python3 tools/test_map_window_fastpath.py
	python3 tools/test_eye_affine_slots.py
	python3 tools/test_eye_projection.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic -Isrc tools/test_scout_map_axis.c -o build/test_scout_map_axis
	./build/test_scout_map_axis
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic -Isrc tools/test_scout_route.c -o build/test_scout_route
	./build/test_scout_route
	$(HOSTCC) -O2 -std=c99 -Wall -Wextra -Werror -pedantic -Isrc tools/test_scout_crossing.c -o build/test_scout_crossing
	./build/test_scout_crossing
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic -Isrc tools/test_scout_map_pack.c -o build/test_scout_map_pack
	./build/test_scout_map_pack
	python3 tools/test_eye_baked_floor.py
	python3 tools/test_eye_haze.py
	mkdir -p build
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_eye_orbit.c -o build/test_eye_orbit
	./build/test_eye_orbit
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_eye_cull.c -o build/test_eye_cull -lm
	./build/test_eye_cull
	python3 tools/gen_eye_recip.py >/dev/null && git diff --exit-code -- src/eye_recip_table.h
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_eye_recip.c -o build/test_eye_recip
	./build/test_eye_recip
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_terrain_food.c -o build/test_terrain_food
	./build/test_terrain_food
	python3 tools/test_colony_hatching.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_colony_growth.c -o build/test_colony_growth
	./build/test_colony_growth
	python3 tools/test_classic_defense.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_colony_foraging.c -o build/test_colony_foraging
	./build/test_colony_foraging
	python3 tools/test_colony_foraging_source.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_food_patch.c -o build/test_food_patch
	./build/test_food_patch
	python3 tools/test_worldgen_workload.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_editor_nest.c -o build/test_editor_nest
	./build/test_editor_nest
	python3 tools/test_editor_menu_cache.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_map_maker.c -o build/test_map_maker
	./build/test_map_maker
	python3 tools/test_map_maker_wiring.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_practice_queen.c -o build/test_practice_queen
	./build/test_practice_queen
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_newgame_presets.c -o build/test_newgame_presets
	./build/test_newgame_presets
	python3 tools/test_hand_maps.py
	python3 tools/test_newgame_preset_wiring.py
	python3 tools/test_map_browse.py
	python3 tools/test_practice_queen_integration.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_mission_catalog.c -o build/test_mission_catalog
	./build/test_mission_catalog
	python3 tools/test_mission_progress_source.py
	python3 tools/test_army_dispatch.py
	python3 tools/test_army_routes.py
	python3 tools/test_empire_worker_spawn.py
	python3 tools/test_battle_pixels.py
	python3 tools/test_battle_workload.py
	python3 tools/test_empire_worker_delete.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_empire_zone_scan.c -o build/test_empire_zone_scan
	./build/test_empire_zone_scan
	python3 tools/test_empire_zone_source.py
	python3 tools/test_city_access.py
	python3 tools/test_city_growth_accounting.py
	python3 tools/test_city_block_optimization.py
	python3 tools/test_city_fires.py
	python3 tools/test_city_emergency_navigation.py
	python3 tools/test_city_budget_range.py
	python3 tools/test_cursor_repeat.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_chase_logic.c -o build/test_chase_logic
	./build/test_chase_logic
	python3 tools/test_world_art.py
	python3 tools/test_map_window.py
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_ambient_water.c -o build/test_ambient_water
	./build/test_ambient_water
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_world_variation.c -o build/test_world_variation
	./build/test_world_variation
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_eye_floor_detail.c -o build/test_eye_floor_detail
	./build/test_eye_floor_detail
	$(HOSTCC) -std=c99 -Wall -Wextra -Werror -pedantic tools/test_eye_scene_motion.c -o build/test_eye_scene_motion
	./build/test_eye_scene_motion
	python3 tools/test_eye_art.py
	python3 tools/test_eye_object_budget.py
	python3 tools/test_large_optimization_pass.py
	python3 tools/test_classic_outcomes.py
	python3 tools/test_eye_world_integrity.py
	python3 tools/test_eye_floor_phase.py
	python3 tools/test_eye_live_halfwords.py
	python3 tools/test_eye_scent_cell.py
	python3 tools/test_eye_compass.py
	python3 tools/test_eye_panel_cache.py
