# Wissensdatenbank_chatbot
Wissensdatenbank ist ein Gandgeschribener Deterministischer Chatbot zur wissensverwaltung. 
Anstelle davon Sprachmodelle mit RAG unkontroliiert in Vektordatenbanken suchen zu lassen 
nutzt dieser Chatbot spezielle SMLs (kleine sprachmodelle) die speziell auf das formulieren von SQL 
queris trainiert wurden. 
Damit ermöglicht der Bot eine Ki gestütze verwaltung von wissen ohne die ungenauigkeit bestehender RAG Systeme.

wärend Chatbots mit RAG anbindung meist sehr leistungsfähige sprachmodelle benötigen 
- insbesondere wenn diese firmenweit und von mehreren personen glecihzeitig genutzt werden sollen - kann ein Determiisticher Cahtbot mit einem bruchteil der benötigten Hardwre-
kapazität ähnlich gute ergebnisse zumindest in einigen bereichen erbringen. 

Dies funktionier vorllem weil hierbei Sprachmodelle eingesetzt werden können die um ein 
vielfaches kleiner und auf eine Sprache spezialisert sind.

Dieser Ansatzt findes sich auch in den modernen Mixture of Expersts Modellen (MOE) wieder, 
bei denen von einer Großen Anzahl an parametern meist nur einge wenige pro aufgabe aktiv sind. 
Die Modelle bestehen also aus Experten die je nach aufgabe angesprochen werden. 
