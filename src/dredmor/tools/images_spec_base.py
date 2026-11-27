# images_spec*.py が共通で使う表
SPEC = []
def add(pat, **kw):
    SPEC.append((pat, kw))
def addm(pat, items):
    SPEC.append((pat, items))
