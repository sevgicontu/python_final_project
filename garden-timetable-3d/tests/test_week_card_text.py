"""Exercise the text layout used before creating any Panda3D entities."""

from pytest import approx

from ui.week_view import fit_name, time_y, wrap_words


def measure(value):
    """Give fake but deterministic width in font ems."""
    return sum(.30 if character == ' ' else .52 for character in value)


def test_word_wrap_preserves_the_longest_sample_course_name():
    title = 'Human Computer Interaction'
    lines = wrap_words(title, 6, measure)
    assert len(lines) > 1
    assert ' '.join(lines) == title
    assert all(measure(line) <= 6 for line in lines)


def test_wrap_preserves_an_unbroken_title_across_lines():
    title = 'InterdisciplinaryNeuropsychopharmacology'
    lines = wrap_words(title, 5, measure)
    assert len(lines) > 1
    assert ''.join(lines) == title
    assert all(measure(line) <= 5 for line in lines)


def test_course_name_reflows_when_the_card_gets_narrower():
    title = 'Human Computer Interaction'
    regular = fit_name(title, .20, .12, measure)
    compact = fit_name(title, .11, .12, measure)
    assert regular is not None and compact is not None
    for font_size, lines in (regular, compact):
        assert font_size > 0
        assert ''.join(''.join(lines).split()) == ''.join(title.split())
    assert compact[0] < regular[0] or len(compact[1]) > len(regular[1])
    assert ' '.join(compact[1]) == title


def test_very_short_event_uses_readable_name_fallback():
    assert fit_name('Human Computer Interaction', .20, .001, measure) is None


def test_start_and_duration_track_minutes_across_grid_heights():
    start, end = 8 * 60, 18 * 60
    for top, bottom in ((.282, -.403), (.22, -.31)):
        assert time_y(start, start, end, top, bottom) == approx(top)
        assert time_y(end, start, end, top, bottom) == approx(bottom)
        first_start = time_y(9 * 60, start, end, top, bottom)
        first_end = time_y(10 * 60 + 30, start, end, top, bottom)
        second_start = time_y(11 * 60, start, end, top, bottom)
        second_end = time_y(13 * 60, start, end, top, bottom)
        assert first_end > second_start
        assert (first_start - first_end) / (second_start - second_end) == approx(90 / 120)
        assert (first_end - second_start) / (top - bottom) == approx(30 / 600)
