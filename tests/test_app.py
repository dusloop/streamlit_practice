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
        for section in ["탐구", "실험", "설계", "원리", "후기"]:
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

    def test_review_contains_source_experiences(self):
        app=self.open_section("후기")
        self.assertIn("전체",app.selectbox[0].options)
        text=" ".join(m.value for m in app.markdown)
        for phrase in ["밤 10시", "조원", "SWOT", "회의", "백팩"]:
            self.assertIn(phrase,text)
        for topic in ["배움","역할","협업","설계","반성","확장"]:
            app.selectbox[0].set_value(topic).run()
            self.assertEqual(len(app.exception),0)

    def test_reflection_survives_navigation(self):
        app=self.open_section("후기")
        app.checkbox[0].check().run()
        app.text_area(key="reflection_note").set_value("압력과 유량을 함께 측정하기").run()
        app.radio(key="section").set_value("탐구").run()
        app.radio(key="section").set_value("후기").run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(app.checkbox[0].value)
        self.assertEqual(app.text_area(key="reflection_note").value,"압력과 유량을 함께 측정하기")


if __name__ == "__main__":
    unittest.main()
