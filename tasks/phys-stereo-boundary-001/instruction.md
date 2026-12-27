Two synchronized rectified views of a static scene are stacked in /workspace/image.png. The upper 450 by 375 image is the left view and the lower one is the right view. In each, integer pixel centers start at (0,0) at the upper left, with x increasing rightward and y downward. Corresponding points have the same row. Horizontal disparity (left x minus right x) lies between 1 and 64 pixels.

For the following left-view pixels in order, report the right-view x coordinate of the same surface point. If that surface is occluded in the right image, report -1 instead. Use these [x,y] queries in the left image:

[[409,228], [401,228], [228,248], [221,248], [398,228]]

At a boundary, judge visibility at the nearest right pixel center to the projection (round half to even). The reference uses measured quarter-pixel disparities. Agreement of left and right disparities within 0.5 pixel at that sample counts as visible. An occluder produces a larger right disparity. All listed queries have valid measurements in both directions.

Write /workspace/answer.json as a UTF-8 JSON array of five finite numbers, in the given order, at most 4096 bytes. Use -1 exactly for an occlusion. For a visible point use a number from 0 through 449 within two pixels inclusive of the unrounded projected x. All five must pass. No other fields or output text.
