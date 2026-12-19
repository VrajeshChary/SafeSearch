from streamlit.testing.v1 import AppTest


def test_sample_reset():
    ui = AppTest.from_file("../app.py", default_timeout=15).run()

    def click(title):
        next(b for b in ui.button if b.label == title).click().run()
        assert not ui.exception

    click("Try a sample file")
    assert len(ui.session_state["items"]) == 8
    click("Mask 7 selected entries")
    assert "result" in ui.session_state
    click("Deselect shown")
    assert "result" not in ui.session_state
    click("Reset selection")
    assert len(ui.session_state["choice"]) == 7
    click("Reset")
    assert "sheet" not in ui.session_state
