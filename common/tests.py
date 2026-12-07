from django.template import Context, Template
from django.test import SimpleTestCase
class StarsFillTest(SimpleTestCase):
    def render(self,value):
        return Template('{% load common_tags %}{{ value|stars }}').render(Context({'value': value}))

    def test_four_shows_four_full_stars_and_one_empty(self):
        html=self.render(4)
        self.assertEqual(html.count('bi-star-fill'),4)
        self.assertEqual(html.count('bi-star"'), 1)
