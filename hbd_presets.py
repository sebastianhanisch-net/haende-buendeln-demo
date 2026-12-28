"""Permalink (nur gültige Werte), Presets und die Liste der Regler. Alle Regler sind Auswahlen; ein Zufall kommt in der App nicht vor."""

from dataclasses import dataclass

import streamlit as st

import hbd_constants as C
from hbd_evaluation import Settings


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    default: str
    options: tuple

    # lo/hi: erste und letzte Auswahl (die Layout-Tests verstellen jeden Regler damit)
    @property
    def lo(self):
        return self.options[0]

    @property
    def hi(self):
        return self.options[-1]


SETTING_SPECS = {
    "moves_radio": SettingSpec("zuege", C.DEFAULT_MOVES, C.MOVE_SETS),
    "group_select": SettingSpec("gruppe", C.DEFAULT_GROUP, C.GROUPS),
    "solver_radio": SettingSpec("weg", C.DEFAULT_SOLVER, C.SOLVERS),
}
PRESET_KEYS = {"moves": "moves_radio", "group": "group_select", "solver": "solver_radio"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen; unbekannte Werte werden ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp and qp[spec.url_param] in spec.options:
            st.session_state[state_key] = qp[spec.url_param]
    st.session_state["permalink_loaded"] = True


def sync_query_params(settings):
    """Die Adresszeile spiegelt die Konfiguration."""
    values = {"moves_radio": settings.moves, "group_select": settings.group, "solver_radio": settings.solver}
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def settings_from_state():
    return Settings(st.session_state["moves_radio"], st.session_state["group_select"], st.session_state["solver_radio"])


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
