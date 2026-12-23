from streamlit.testing.v1 import AppTest


def test_demo():
    at = AppTest.from_file("../app.py", default_timeout=90).run()
    assert not at.exception
    old = at.metric[0].value
    at.selectbox(key="mask").select(0.5).run()
    assert not at.exception and at.metric[0].value != old
    at.sidebar.button[0].click().run()
    assert at.metric[0].value == old
    for name in ["Physics", "Evidence", "Replay", "Engineering brief"]:
        at.radio(key="page").set_value(name).run()
        assert not at.exception
        if name == "Replay":
            at.main.button[0].click().run()
            assert "duplicate" in at.warning[0].value
            at.main.button[1].click().run()
            assert not at.warning
    at.main.button[0].click().run()
    assert not at.exception and len(at.get("download_button")) == 2
