# **_( Aufgabenverteilung im Team – Beitrag von Homam Alshikh )._**

Im Rahmen unseres Projekts war ich hauptsächlich für den Bereich der LLM-Integration und die Anbindung des KI-Modells an unser Backend verantwortlich.

Zu Beginn habe ich mich mit der bestehenden Projektstruktur vertraut gemacht und die benötigte Entwicklungsumgebung eingerichtet.
Dabei habe ich unter anderem die Python-Umgebung (Virtual Environment), Abhängigkeiten und die Konfiguration der benötigten API-Zugänge vorbereitet.

Ein zentraler Teil meiner Arbeit war die Integration der Chat-AI-API (SAIA) in unser Projekt. Dafür habe ich den LLM-Client implementiert, sodass unser 
Backend mit dem bereitgestellten KI-Modell kommunizieren kann. Da die SAIA-Plattform OpenAI-kompatibel ist, wurde die Verbindung über 
die OpenAI-Python-Bibliothek umgesetzt und entsprechend mit dem SAIA-Endpunkt und dem API-Key konfiguriert.

Außerdem habe ich den Prompting-Teil entwickelt und eingebunden. Dazu gehört der Prompt Builder, welcher aus dem übergebenen Quellcode 
eine passende Anfrage für das KI-Modell erstellt. Dadurch kann das Modell automatisch passende Unit-Tests für eine gegebene Python-Funktion generieren.

Zusätzlich habe ich die Feedback-Loop-Struktur vorbereitet und mit der LLM-Funktion verbunden. 
Diese ermöglicht es später, generierte Tests anhand von Testergebnissen und Coverage-Informationen weiter zu verbessern. 
Die eigentliche Testausführung und Coverage-Messung gehören zum P2-Bereich und wurden daher nur vorbereitet, aber nicht vollständig implementiert.

Ein weiterer Schritt war die Integration meiner Arbeit in das Backend. Dafür habe ich den bestehenden FastAPI-Endpunkt /generate-tests angepasst, 
sodass eingehende Anfragen nicht mehr mit Mock-Daten beantwortet werden, sondern tatsächlich den LLM-Prozess starten und die generierten Tests zurückgeben.

Während der Entwicklung habe ich außerdem die Funktionsweise der API-Kommunikation überprüft, Tests mit dem KI-Modell durchgeführt 
und die Änderungen anschließend über Git in das gemeinsame Repository integriert.

Zusammenfassend lag mein Schwerpunkt auf der Verbindung zwischen Backend und KI-Modell sowie darauf, 
die Grundlage für die automatische Testgenerierung zu schaffen.

============================================

