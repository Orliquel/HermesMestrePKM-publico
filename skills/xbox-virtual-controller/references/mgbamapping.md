# Controle virtual / mGBA

O script usa nomes de botões Xbox: `a`, `b`, `x`, `y`, `start`, `select`, `lb`, `rb`, `ls`, `rs`, `guide`; direcionais `up`, `down`, `left`, `right`; gatilhos `lt`, `rt`.

Exemplos: `tap --target a --duration 0.12`, `tap --target up --duration 0.12`, `status`. Um nome Xbox não é o índice numérico mostrado pelo mGBA, nem uma tecla do teclado. Não deduza o vínculo GBA/Xbox de uma tabela antiga contraditória; preserve o mapeamento que já funciona e confira as configurações visíveis quando houver motivo concreto.

A ponte opcional usa por padrão J/K/U/I para A/B/X/Y, WASD para D-pad, Enter para Start e Backspace para Select. `status` informa o mapa da ponte, não as configurações internas do mGBA. Setas não são mapeadas automaticamente; a ponte atual processa botões e D-pad. Para gatilhos/analógicos, use `trigger`/`axis`.

Ao confirmar um menu, use o botão correspondente ao contexto observado. Não diagnostique defeito no controle só porque START não confirmou uma seleção que esperava A.
