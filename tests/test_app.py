"""Exercise the public Streamlit flows, including meaningful boundary inputs."""
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


APP = str(Path(__file__).resolve().parents[1] / "app.py")


class AppFlows(unittest.TestCase):
    def open_section(self, name):
        app = AppTest.from_file(APP, default_timeout=20).run()
        self.assertEqual(len(app.exception), 0)
        app.radio(key="section").set_value(name).run()
        self.assertEqual(len(app.exception), 0)
        return app

    def test_each_section_renders_without_exceptions(self):
        app = AppTest.from_file(APP, default_timeout=20).run()
        for section in ["탐구", "실험", "설계", "원리", "보안", "성찰"]:
            with self.subTest(section=section):
                app.radio(key="section").set_value(section).run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(app.radio(key="section").value, section)

    def test_zero_efficiency_produces_zero_energy_and_power(self):
        app = self.open_section("실험")
        app.slider(key="efficiency").set_value(0).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual([m.value for m in app.metric], ["0.000 Wh", "0.000 W", "0 J"])

    def test_zero_steps_produces_zero_energy_and_power(self):
        app = self.open_section("실험")
        app.slider(key="steps").set_value(0).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual([m.value for m in app.metric], ["0.000 Wh", "0.000 W", "0 J"])

    def test_zero_design_weights_explains_missing_judgement(self):
        app = self.open_section("설계")
        for i in range(4):
            app.slider(key=f"weight_{i}").set_value(0)
        app.run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.metric), 0)
        self.assertTrue(any("하나 이상의 중요도" in w.value for w in app.warning))
        app.slider(key="weight_0").set_value(1).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.metric), 2)

    def test_hash_matching_and_changed_message(self):
        app = self.open_section("보안")
        original = app.text_input[0].value
        app.text_input[1].set_value(original).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.code[0].value, app.code[1].value)
        self.assertTrue(any("입력이 같아" in s.value for s in app.success))
        app.text_input[1].set_value(original + "x").run()
        self.assertNotEqual(app.code[0].value, app.code[1].value)
        self.assertTrue(any("암호화가 아닙니다" in i.value for i in app.info))

    def test_all_security_scenarios_and_reflections(self):
        app = self.open_section("보안")
        for scenario in ["데이터 전송", "의심스러운 연결", "감염 의심"]:
            app.selectbox[0].set_value(scenario).run()
            self.assertEqual(len(app.exception), 0)
        app.radio(key="section").set_value("성찰").run()
        for reflection in ["이해", "협업", "계획", "확장"]:
            app.selectbox[0].set_value(reflection).run()
            self.assertEqual(len(app.exception), 0)
        app.checkbox[0].check().run()
        self.assertTrue(app.checkbox[0].value)

    def test_reflection_survives_navigation(self):
        app=self.open_section("성찰")
        app.checkbox[0].check().run()
        app.text_area(key="reflection_note").set_value("압력과 유량을 함께 측정하기").run()
        app.radio(key="section").set_value("탐구").run()
        app.radio(key="section").set_value("성찰").run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(app.checkbox[0].value)
        self.assertEqual(app.text_area(key="reflection_note").value,"압력과 유량을 함께 측정하기")


if __name__ == "__main__":
    unittest.main()
