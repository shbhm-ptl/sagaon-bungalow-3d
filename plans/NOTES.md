# Plans 13, 14 and 15 (2 January 2027)

The design changed: arched porch on the left with a terrace on top, sloped slate roof, no roof terrace. Based on six pictures (Front 1 to Front 6, sheet A-05 of `Plans_13_14_15.pdf`). Plan 10 and its 3D model stay in the project until one of these is picked.

- Asked for: 2 bedrooms down, 3 up, 1,600 to 2,000 sq ft carpet area per floor, a much bigger living room, ceilings 11'-6". It should feel like a village house, not a city flat.
- Plan 13: the engineer's layout, made bigger. Plan 14: both ground floor bedrooms on one side. Plan 15: one open hall, half of the living room double height.
- Carpet area is everything inside the outside walls, inside walls included, without porch, verandah and balconies. Plan 10 had about 1,370 sq ft per floor measured the same way.
- Rules kept: no bathroom above kitchen, dining or pooja, no bathroom next to the pooja, no balcony that joins front and back. `tools/drawings/check13.py` checks these, and doors, furniture and windows.
- The water tanks go in the small box behind the front roof. In Plans 14 and 15 it stands on the walls of the stairs.

# Plan 10, version 2: what was decided and what the engineer needs to know

**Decided**

- Ground floor: walls, doors, windows and stairs exactly as in the engineer's drawing. Upper floor: Plan 10, three suites.
- Ceilings 11'-6" clear on both floors, so floor to floor is 12'-2". Doors 8'-0", big windows and sliding doors up to 8'-8".
- Roof 5: flat terrace with a deep molded edge, stair room and tank room under one tiled roof, open frame in front. The edge steps back only at the front, over the entrance. Left, back and right are straight.
- Balconies: the original ones, white stone posts and a black iron railing, 3'-5" high. Version 1 had glass with terracotta corners, which was dropped on 28 December 2026. The roof did not change.
- The space under the engineer's stairs is closed: storage and the electrical cupboard, doors facing the passage.

**For the engineer**

- Is 11'-6" the clear height, or floor to floor?
- The long flight of the engineer's stairs has 18 steps without a landing. The Maharashtra rules (UDCPR 9.29.3) say at most 15.
- A beam of 22'-9" across the living room carries the wall between bedroom 5 and the stairs.
- The waste pipe of bathroom 5 has to cross under its floor to the left wall, above the foot of the stairs. Lower the slab there, or cover the pipe.
- Bathroom 1: his label says 8'-3", his drawing measures 7'-9".
- Two 1,000 litre tanks stand in the tank room, about 2 tonnes when full.
- The rest (areas, rule check, beams, open questions) is on sheets A-00 and A-09 of `Plan_10.pdf`.

## Plans 10, 11 and 12 (28 December 2026)

Asked for: the ground floor exactly as in the engineer's PDF, an upper floor designed on top of it, 11'-6" ceilings, a roof between the big one in the reference photo and the small flat one from the start, and balconies inspired by a second photo (terracotta screens, wood, glass), not copied.

- Ground floor walls, doors, windows and stairs are traced from the engineer's PDF. Porch, terrace and furniture are added.
- 11'-6" is taken as clear height, so floor to floor is 12'-2". The engineer's 25 steps then become 5.84" high.
- The upper floor covers the foot of the engineer's stairs. That corner, 4'-5½" x 8'-0", becomes bathroom 5 or storage 2. The stairs to the roof turn back over the first flight: 22 steps of 6¾".
- Plan 10: three suites with three walk-in closets. Plan 11: family lounge in front, all bedrooms above ground floor rooms. Plan 12: one main suite with a long dressing room.
- In Plans 10 and 12 a 22'-9" beam has to carry a wall across the living room.
- The engineer's label for bathroom 1 says 8'-3", his drawing measures 7'-9".
- Plan 10 was picked the same day.

# Plan 9, version 3: what was decided and what the engineer needs to know

**Rooms**

- The pooja has storage 2 on one side and walk-in closet 3 on the other. No bathroom shares a wall with it.
- No bathroom is above the kitchen and dining area.
- Bathroom 3 is above bathroom 1, bathroom 4 is above bathroom 2, and bathroom 5 is above storage 1.
- Storage 2 opens to balcony 6 (back left). The porch opens to both front terraces.

**Roof**

- This is Roof 3. Tiled slope over the front half with a triangle (pediment) over the entrance, on two columns that stand on the porch. Open terrace at the back.
- The left, back and right roof edges run in one straight line, 4 feet outside the house walls, also where there is no balcony below. The engineer needs to size this 4-foot overhang for its own weight plus the stone railing on its edge.
- The slope ends at an upright wall, not on the flat terrace, so water can't collect in a joint there.
- Gutters along all edges of the slope. Terrace floor falls towards the four rain pipes, which go down along the house walls, so each one passes through the roof slab. Seal around each pipe.
- Sunroof on the back (east) slope of the stair room roof, away from the monsoon wind and the afternoon sun.

**Water**

- Two 1,000 litre tanks in a tank room behind the front slope, open to the terrace through a double door. Full, they weigh about 2 tonnes together. They stand side by side, on both sides of the wall between the living room and bedroom 2, so the engineer can carry them on that wall line. They are only about 6 to 9 feet above the upstairs showers, so plan a small pressure pump.
- Four rain pipes (blue dots on the plan) lead to an underground tank in the left yard, 5'-0" clear of the terrace wall, then to a pit that lets extra water soak into the ground.
- Waterproofing on the roof, balconies, bathrooms and around the sunroof. Balcony floors lower than the rooms, each with its own drain.

**Power and cables**

- Solar: 12 panels facing south on the back terrace, low enough to stay behind the edge. They can be added later, so plan the fixing points and the cable pipe now.
- Electrical cupboard under the stairs: meter, inverter, batteries and internet box. One pipe for all cables from here up to the roof.
- All power, internet, TV and camera cables run in pipes inside the walls and slabs. Place the empty pipes before the slabs are poured and the walls are plastered, with a few spare ones.

**Sizes**

- All sizes are in `Plan_9.pdf`, ten sheets from A-00 (cover) to A-09 (points for the engineer). The README has the list. `blender/measure.py` measures the finished 3D model from wall to wall and floor to ceiling and compares it with the plan. All 20 rooms match.
- Room sizes are between bare brick walls. Plaster takes about half an inch off each side.
- Ceilings are 9'-10" on the ground floor and 9'-8" upstairs. That leaves 8 and 10 inches for plaster, a 5 inch slab, waterproofing and floor.
- Railings: stairs and balconies 3'-5", roof 3'-8" with 3'-11" posts. Garden wall 4'-11".
- The stone lattice on the right side is a real open screen, 7'-10" wide. The bathrooms on that side get their air through it. A closed duct would be too narrow (2'-0", the rule is about 3'-0").
- Checked against the Maharashtra building rules (UDCPR 2020), chapter 9. They have extra rules for the Bhiwandi Surrounding Notified Area (10.13). Ask which office covers this plot, and which distances to the plot edges apply.

**Not in the model, the engineer decides**

- Foundations, columns, beams and steel. Columns can be wider than the 9 inch walls and then show in some room corners.
- Beams under the upstairs walls that stand over the open living room. Sheet A-09 marks them in red, about 70 feet in all.
- Fixing of the moldings at the roof and balcony edges. They must be light parts (GRC or coated foam) on a slim concrete edge, because solid concrete is too heavy for a 4'-0" overhang.

**Still open**

- Is walk-in closet 3 wanted, or should that space be something else?
- Column positions, slab thickness and floor height (drawn at 10'-6" floor to floor).
- Bedroom 4: its only opening is the glass balcony door. Ask if that counts as its window, or add one on the side wall.
- The pooja has no window. A small vent high up in the back wall would let the lamp and incense smoke out.
- The upper hall is only 3'-3" (0.99 m) wide in front of the pooja and storage 2. The rule for corridors is 1.0 m. Making the pooja and walk-in closet 3 between 6 and 9 inches shorter gives 3'-9" or 4'-0".
- Position and size of the rain tank. It needs the plot survey.
