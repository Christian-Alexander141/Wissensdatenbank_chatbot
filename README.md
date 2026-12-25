Hier ist eine überarbeitete Version mit korrigierter Rechtschreibung, Grammatik und Zeichensetzung:

# Wissensdatenbank-Chatbot

Der Wissensdatenbank-Chatbot ist ein manuell programmierter, deterministischer Chatbot zur Wissensverwaltung. Anstatt Sprachmodelle mit RAG unkontrolliert in Vektordatenbanken suchen zu lassen, nutzt dieser Chatbot spezielle SMLs (kleine Sprachmodelle), die gezielt auf die Formulierung von SQL-Abfragen trainiert wurden. Dadurch ermöglicht der Bot eine KI-gestützte Wissensverwaltung ohne die Ungenauigkeiten bestehender RAG-Systeme.

Während Chatbots mit RAG-Anbindung meist sehr leistungsfähige Sprachmodelle benötigen, insbesondere wenn sie firmenweit und von mehreren Personen gleichzeitig genutzt werden sollen, kann ein deterministischer Chatbot mit einem Bruchteil der erforderlichen Hardwarekapazität in einigen Bereichen ähnlich gute Ergebnisse erzielen.

Dies funktioniert vor allem, weil Sprachmodelle eingesetzt werden können, die um ein Vielfaches kleiner und auf eine Sprache spezialisiert sind.

Dieser Ansatz findet sich auch in modernen Mixture-of-Experts-Modellen (MoE) wieder. Bei diesen Modellen sind von einer großen Anzahl an Parametern meist nur wenige pro Aufgabe aktiv. Die Modelle bestehen aus verschiedenen Experten, die je nach Aufgabe aktiviert werden.