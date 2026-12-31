-- A política deste produto prevê exatamente uma interface por unidade.
CREATE VIEW vinculos AS
SELECT DISTINCT serial, mac
FROM leituras
WHERE serial <> '' AND mac IS NOT NULL;

CREATE VIEW mac_compartilhado AS
SELECT mac FROM vinculos GROUP BY mac HAVING COUNT(*) > 1;

CREATE VIEW serial_ambiguo AS
SELECT serial FROM vinculos GROUP BY serial HAVING COUNT(*) > 1;

CREATE VIEW excecoes AS
SELECT evento, 'MAC_AUSENTE' AS motivo FROM leituras WHERE trim(mac_original) = ''
UNION ALL
SELECT evento, 'MAC_INVALIDO' FROM leituras WHERE trim(mac_original) <> '' AND mac IS NULL
UNION ALL
SELECT evento, 'SERIAL_AUSENTE' FROM leituras WHERE serial = ''
UNION ALL
SELECT l.evento, 'MAC_COMPARTILHADO' FROM leituras l JOIN mac_compartilhado USING(mac)
WHERE l.serial <> ''
UNION ALL
SELECT l.evento, 'SERIAL_COM_VARIOS_MACS' FROM leituras l JOIN serial_ambiguo USING(serial)
WHERE l.mac IS NOT NULL;

CREATE VIEW relatorio AS
SELECT e.motivo, l.evento, l.lote, l.linha, l.etapa, l.serial_original, l.mac_original,
       l.serial, l.mac AS mac_normalizado
FROM excecoes e JOIN leituras l USING(evento);
