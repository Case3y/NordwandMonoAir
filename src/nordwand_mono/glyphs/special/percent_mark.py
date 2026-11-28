from copy import copy

from nordwand_mono.draw.loop import draw_loop
from nordwand_mono.draw.parallelogramm import draw_parallelogramm, parallelogramm_delta
from nordwand_mono.glyphs import Glyph


class PercentMarkGlyph(Glyph):
    name = "percent_mark"
    unicode = "0x25"
    offset = 0
    width_ratio = 1.2
    offset_ratio_x = 0.45
    offset_ratio_y = 0.45
    zero_ratio = 0.4
    zero_width_ratio = 0.47
    zero_stroke_ratio = 0.96
    # Ring stroke the counter size was designed for. Increasing zero_stroke_ratio
    # above this grows the rings outward, so the counters keep their size.
    counter_stroke_ratio = 0.82
    stroke_ratio = 0.85
    max_slash_to_ring_ratio = 1.32

    def italic_fit_reference(self):
        """Outline the italic fit is measured against, at the original weight.

        The lighter slash and heavier rings change the glyph box, and the
        italic fit would then rescale the whole sign. Measuring the fit against
        the original outline keeps the rings and spacing where they were drawn.
        """
        reference = copy(self)
        reference.stroke_ratio = 1
        reference.max_slash_to_ring_ratio = float("inf")
        reference.zero_stroke_ratio = self.counter_stroke_ratio
        return reference

    def draw(self, pen, dc):
        body = dc.body_bounds(
            offset=self.offset, height="cap", width_ratio=self.width_ratio
        )
        design_width = self.zero_width_ratio * body.width
        design_height = self.zero_ratio * body.height
        # Grow the rings outward from their design boxes, keeping the counters.
        grow = (self.zero_stroke_ratio - self.counter_stroke_ratio) * dc.stroke_alt
        width = design_width + 2 * grow
        height = design_height + 2 * grow
        offset_x = max(self.offset_ratio_x * body.width, design_width) / 2
        offset_y = self.offset_ratio_y * body.height / 2
        ring_stroke = self.zero_stroke_ratio * dc.stroke_alt
        slash_stroke = min(
            self.stroke_ratio * dc.stroke_x, self.max_slash_to_ring_ratio * ring_stroke
        )
        # Thin both long edges equally, so the slash keeps its centreline and
        # angle. The fit reference above keeps the italic scale unchanged.
        original_section = parallelogramm_delta(
            dc.stroke_x, body.x1, body.y1, body.x2, body.y2
        )
        section = original_section * slash_stroke / dc.stroke_x
        inset = (original_section - section) / 2
        draw_parallelogramm(
            pen,
            slash_stroke,
            body.x1 + inset,
            body.y1,
            body.x2 - inset,
            body.y2,
            overwrite_section=section,
        )

        centers = (
            (body.x1 + offset_x, body.y2 - offset_y),
            (body.x2 - offset_x, body.y1 + offset_y),
        )
        for cx, cy in centers:
            draw_loop(
                pen,
                ring_stroke,
                ring_stroke,
                cx - width / 2,
                cy - height / 2,
                cx + width / 2,
                cy + height / 2,
                body.hx * width / body.width,
                body.hy * height / body.height,
            )
