# BIP 15: ANT.EYE projection

The camera picks its distance and span tables once before projecting the floor;
each visible row uses two sequential loads. The original and chase cameras
retain their original projection constants, cut-in rows and 16-byte DMA layout.
No extra RAM tables and no rules, saves, art or link-protocol changes.

GCC 12.2.1 ARM7TDMI disassembly shows 37 → 26 instruction slots in the
recurring IWRAM loop (including predicated slots and the back edge), and
308 → 248 routine bytes. This is an instruction count, not measured frame rate.
The full host suite passed, including 16,384 exact before/after table cases
for both cameras, all headings and 32 camera states with untouched guard rows.
The mGBA two-cartridge DUAL VIEW replay passed camera entry, link input,
role swap and safe exit. The solo mGBA chase replay verified both renderers,
orbit without movement and Select cycling; its later berry pickup assertion
fails on both BIP14 and BIP15. Physical hardware was not tested.
