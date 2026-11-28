from math import cos, radians, sin

from nordwand_mono.glyphs import Glyph


class AsteriskGlyph(Glyph):
    name = "asterisk"
    unicode = "0x2A"
    offset = 0
    stroke_ratio = 1.30

    def draw(self, pen, dc):
        stroke = self.stroke_ratio * dc.stroke_alt
        half_stroke = stroke / 2
        root_half = 0.375 * stroke
        center_x = dc.window_width / 2 + self.offset
        center_y = dc.math + 0.03 * dc.x_height

        arm_step = radians(72)
        half_step = arm_step / 2
        notch_radius = root_half / sin(half_step)
        root_distance = notch_radius * cos(half_step)
        angles = tuple(radians(90 - 72 * index) for index in range(5))
        lengths = tuple(
            ratio * dc.x_height for ratio in (0.48, 0.455, 0.47, 0.47, 0.455)
        )

        def point(angle, along, across):
            dx, dy = cos(angle), sin(angle)
            return (
                center_x + along * dx - across * dy,
                center_y + along * dy + across * dx,
            )

        def taper_points(angle, length, side):
            # Start tangent to the straight edge and taper all the way to the notch.
            start = 0.57 * length
            span = start - root_distance
            return (
                point(angle, start, side * half_stroke),
                point(angle, start - 0.36 * span, side * half_stroke),
                point(
                    angle,
                    root_distance + 0.40 * span,
                    side * (root_half + 0.28 * (half_stroke - root_half)),
                ),
            )

        pen.moveTo(point(angles[0], lengths[0], half_stroke))
        for index, (angle, length) in enumerate(zip(angles, lengths)):
            next_index = (index + 1) % len(angles)
            next_angle, next_length = angles[next_index], lengths[next_index]
            start, first_control, second_control = taper_points(angle, length, -1)
            notch = point(angle - half_step, notch_radius, 0)
            pen.lineTo(point(angle, length, -half_stroke))
            pen.lineTo(start)
            pen.curveTo(first_control, second_control, notch)

            start, first_control, second_control = taper_points(next_angle, next_length, 1)
            pen.curveTo(second_control, first_control, start)
            if next_index:
                pen.lineTo(point(next_angle, next_length, half_stroke))
        pen.closePath()
