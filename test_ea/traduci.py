"""Traduce un file .mq4 in C++ includibile dall'emulatore: solo differenze di sintassi, nessuna di logica."""
import re


def traduci(percorso):
    s = open(percorso).read()
    s = re.sub(r"^#property.*$", "", s, flags=re.M)
    s = re.sub(r"^input ", "", s, flags=re.M)
    s = re.sub(r"D'(\d+\.\d+\.\d+ \d+:\d+)'", r'StringToTime("\1")', s)
    s = s.replace("string nome = Symbol(), pezzi[];", "string nome = Symbol(); std::vector<string> pezzi;")
    return re.sub(r"\bNULL\b", "nullptr", s)
