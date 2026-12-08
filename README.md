# gow-soe-save-editor-ps4-
A Quick save editor for Sons of Sparta (ps4), don't know if works on other platforms.

Should use Apollo save tool to get save file and load on ps4 after editting.

GOD OF WAR: SONS OF SPARTA - WALLET EDITOR
==========================================

REQUISITOS
----------
- Save do jogo descriptografado.
- Windows 10 ou 11.
- Para compilar: Python 3.10 ou superior.

COMPILACAO
----------
1. Coloque estes arquivos na mesma pasta:
   - gow_sons_sparta_editor.py
   - gerar_exe_windows.bat

2. Execute gerar_exe_windows.bat.

3. Aguarde a compilacao.

4. O executavel sera criado em:
   dist\GodOfWar_SonsOfSparta_WalletEditor.exe

UTILIZACAO
----------
1. Abra o programa.
2. Clique em "Abrir save .dat".
3. Selecione o save descriptografado.
4. Edite a quantidade desejada.
5. Clique em "Exportar save editado".
6. Escolha um novo nome para o arquivo.

O save original nao sera sobrescrito.

ITENS
-----
O editor permite alterar exclusivamente os 20 IDs
explicitamente cadastrados no programa.

Os sete materiais adicionados recentemente foram
identificados no catalogo HTML do editor de referencia,
mas sua insercao em saves ainda precisa ser testada
individualmente no jogo.

COMPORTAMENTO
-------------
- Itens existentes: atualiza a quantidade.
- Itens ausentes: insere somente quando a quantidade
  definida for maior que zero.
- FoundItems: adiciona a flag quando o item passa de
  quantidade zero para uma quantidade positiva.
- Quantidade reduzida para zero: nao remove FoundItems.
- Registros repetidos dos itens autorizados: consolida
  em um unico registro.
- Itens fora da lista autorizada: preservados sem alteracao.
- Equipamentos, habilidades e itens de missao: nao sao
  editados intencionalmente.

IMPORTANTE
----------
Esta versao ainda precisa de testes práticos no jogo.
Comece utilizando uma cópia do save e mantenha sempre
o arquivo original guardado.

A compilacao do EXE nao significa que todas as alteracoes
foram validadas pelo jogo.
