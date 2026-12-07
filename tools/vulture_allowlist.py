"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

Qt calls a widget's event handlers; Flet reads the page's settings; the tests
(and Number Go Up's) read ``looking`` and ``rebuilds``; Number Go Up's Side
Quests card shows ``note``. Rewrite with
``python -m vulture src --min-confidence 60 --make-whitelist``, only after checking.
"""

_.looking  # unused property (src\greenhouse\desktop\panel.py:59)
_.mousePressEvent  # unused method (src\greenhouse\desktop\view.py:55)
_.paintEvent  # unused method (src\greenhouse\desktop\view.py:71)
_.bgcolor  # unused attribute (src\greenhouse\phone\app.py:61)
_.on_app_lifecycle_state_change  # unused attribute (src\greenhouse\phone\app.py:72)
_.rebuilds  # unused attribute (src\greenhouse\tracker.py:27)
note  # unused function (src\greenhouse\words.py:88)
