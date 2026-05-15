#!/usr/bin/env python3
"""
Test script pour diagnostiquer l'erreur ValueError dans mécanique quantique
"""
import sys
import os
sys.path.insert(0, os.getcwd())

# Mock streamlit minimal
class MockST:
    @staticmethod
    def markdown(text): pass
    @staticmethod
    def tabs(tabs_list): return [MockTab() for _ in tabs_list]
    @staticmethod
    def columns(cols): return [MockCol() for _ in cols]
    @staticmethod
    def slider(label, min_val, max_val, value, step=1.0): return value
    @staticmethod
    def checkbox(label, value=False): return value
    @staticmethod
    def selectbox(label, options, **kwargs): return options[0] if options else None
    @staticmethod
    def metric(label, value): pass
    @staticmethod
    def plotly_chart(fig, **kwargs): pass
    @staticmethod
    def expander(label, **kwargs): return MockExpander()
    @staticmethod
    def latex(text): pass
    @staticmethod
    def dataframe(df, **kwargs): pass

class MockTab:
    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockCol:
    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockExpander:
    def __enter__(self): return self
    def __exit__(self, *args): pass

sys.modules['streamlit'] = MockST()
sys.modules['plotly'] = type('MockPlotly', (), {'graph_objects': type('MockGO', (), {'Figure': lambda: None, 'Scatter': lambda **kwargs: None, 'Surface': lambda **kwargs: None})})()
sys.modules['plotly.subplots'] = type('MockSubplots', (), {'make_subplots': lambda **kwargs: type('MockFig', (), {'add_trace': lambda *args, **kwargs: None, 'add_vline': lambda *args, **kwargs: None, 'add_hline': lambda *args, **kwargs: None, 'add_vrect': lambda *args, **kwargs: None, 'update_layout': lambda *args, **kwargs: None, 'update_xaxes': lambda *args, **kwargs: None, 'update_yaxes': lambda *args, **kwargs: None})()})

try:
    from mecanique_quantique import mecanique_quantique_page
    print("✅ Import réussi")
    print("🔍 Test de l'exécution...")
    mecanique_quantique_page()
    print("✅ Exécution réussie")
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()