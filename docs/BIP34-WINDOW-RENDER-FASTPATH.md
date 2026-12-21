# BIP34: one window validation for each terrain+decoration pair
Full map refreshes, newly exposed columns/rows, and damage tiles now
use one ring index and one visibility check for both ground and decor.
Scent, berry, nest and Empire display logic are unchanged. Direct
decoration-only updates still perform their own world/ring guards.
The host test compares every output on 324 camera/dimension/mode cases;
release-ROM tests compare live flood tilemaps and movement.
