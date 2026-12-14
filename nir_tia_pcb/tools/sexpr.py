# -*- coding: utf-8 -*-
"""Minimalny parser/dumper S-wyrażeń KiCad (wystarczający do edycji .kicad_mod)."""


def parse(text):
    i, n = 0, len(text)

    def tok():
        nonlocal i
        while i < n and text[i] in " \t\r\n":
            i += 1
        if i >= n:
            return None
        c = text[i]
        if c in "()":
            i += 1
            return c
        if c == '"':
            j = i + 1
            buf = []
            while j < n:
                if text[j] == "\\":
                    buf.append(text[j + 1])
                    j += 2
                    continue
                if text[j] == '"':
                    break
                buf.append(text[j])
                j += 1
            i = j + 1
            return ("str", "".join(buf))
        j = i
        while j < n and text[j] not in " \t\r\n()":
            j += 1
        s = text[i:j]
        i = j
        return s

    def build():
        nonlocal i
        t = tok()
        if t != "(":
            return t
        out = []
        while True:
            t = tok()
            if t is None:
                return out
            if t == ")":
                return out
            if t == "(":
                # cofnij o 1 i zbuduj podlistę
                i -= 1
                out.append(build())
            else:
                out.append(t)

    return build()


def _atom(x):
    if isinstance(x, tuple):
        return '"' + x[1].replace('"', '\\"') + '"'
    return str(x)


def dump(node, indent=0):
    pad = "\t" * indent
    if not isinstance(node, list):
        return _atom(node)
    # listy proste (same atomy) w jednej linii
    if all(not isinstance(c, list) for c in node):
        return pad + "(" + " ".join(_atom(c) for c in node) + ")"
    parts = [pad + "(" + (_atom(node[0]) if node else "")]
    for c in node[1:]:
        if isinstance(c, list):
            parts.append(dump(c, indent + 1))
        else:
            parts.append("\t" * (indent + 1) + _atom(c))
    return "\n".join(parts) + "\n" + pad + ")"


def has_atom(node, value):
    if not isinstance(node, list):
        return _atom(node).strip('"') == value
    return any(has_atom(c, value) for c in node)
