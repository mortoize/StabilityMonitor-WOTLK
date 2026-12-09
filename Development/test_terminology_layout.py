"""Reviewed HU terminology and bounded, addon-owned button captions (Lua 5.1)."""
import unittest
from test_localization import runtime

CASES = [('/mst start | stop | status | libs | trace', '/mst start | stop | status | libs | trace')]
ALIASES = []
HAS_BUTTON_LAYOUT = False

def client():
    v=runtime('huHU')
    if v.globals().L is None:v.globals().L=v.globals().A.Locale
    return v

class TerminologyLayoutTests(unittest.TestCase):
    def test_game_terms_ignore_obsolete_inline_hungarian(self):
        v=client()
        for i,term in enumerate(('Guild','Main','Alt','Class','Spec','Spell','Talent','Glyph','Quest','Loot','Cooldown','Premade','Healer','Tank','Strength','Armor Penetration')):
            with self.subTest(case=i):
                v.globals().term=term
                self.assertEqual(v.eval('L:Text(term,"Elavult magyarítás")'),term)

    def test_reviewed_hungarian_reaches_legacy_and_catalog_paths(self):
        v=client();g=v.globals()
        for i,(english,expected) in enumerate(CASES):
            with self.subTest(case=i):
                g.english=english;g.expected=expected
                self.assertEqual(v.eval('L:Text(english,"obsolete translation")'),expected)
                self.assertEqual(v.eval('L:TextID(L.englishIndex[english])'),expected)
                self.assertEqual(v.eval('L:Source(english)'),expected)

    def test_unreviewed_manual_text_and_non_hungarian_locale_keep_their_contract(self):
        v=client();g=v.globals()
        self.assertEqual(v.eval('L:Text("Uncatalogued local caption","Egyedi felirat")'),'Egyedi felirat')
        for i,(english,_) in enumerate(CASES):
            with self.subTest(case=i):
                g.english=english
                for code in ('enUS','deDE','frFR','ruRU','zhCN'):
                    g.code=code
                    self.assertEqual(v.eval('L:Text(english,"obsolete translation",code)'),v.eval('L:TextID(L.englishIndex[english],code)'))
        self.assertEqual(v.eval('GetLocale()'),'huHU')


if __name__=='__main__':unittest.main()
