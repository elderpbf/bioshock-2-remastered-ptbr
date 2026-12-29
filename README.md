Download: https://github.com/elderpbf/bioshock-2-remastered-ptbr/releases/latest/download/BioShock-2-Remastered-PTBR.zip

BioShock 2: Legacy Edition (antigo BioShock 2 Remastered) em português do Brasil
================================================================================

Tradução de fã, gratuita, sem ligação com a 2K. Traduz legendas, menus, objetivos, diários em áudio,
mensagens de rádio, tônicos, placas, pôsteres, jornais e o Covil de Minerva (Minerva's Den). Também
legenda os filmes dos plasmídeos, que no original não têm legenda em nenhum idioma.

Foi feita com o Claude a partir dos textos em inglês do próprio jogo. Umas 60 frases curtas (placas e
objetos) não têm texto em inglês e vieram das traduções oficiais em espanhol e francês da 2K. O que é
igual ao primeiro jogo usa a mesma tradução dele, para os nomes baterem nos dois.
Os arquivos da tradução são só o texto do jogo e as telas que mostram as legendas dos filmes dos
plasmídeos. O único programa é o INSTALAR.bat (com o instalar.ps1),
que faz o mesmo que a instalação manual abaixo; dá para abrir os dois no Bloco de Notas e conferir.

Feita para a versão da Steam, já com a atualização de dezembro de 2026. Na versão da Epic não foi
testada. Possivelmente funciona também no Mac, mas eu não tenho um para testar.

O primeiro jogo também tem tradução, em https://github.com/elderpbf/bioshock-remastered-ptbr


Duas opções
-----------

- Nomes originais: Big Daddy, Big Sister, Little Sister, Splicer...
- Nomes traduzidos: Paizão, Irmãzona, Irmãzinha, Enxertado...

O resto do texto é igual nas duas.


Como instalar
-------------

O jeito fácil é fechar o jogo, dar dois cliques em INSTALAR.bat e escolher a opção. Ele acha o jogo na
Steam sozinho e copia os arquivos.

Para instalar na mão:

1. Na Steam, clique com o botão direito em BioShock 2 > Gerenciar > Ver arquivos locais.
   A pasta do jogo continua se chamando BioShock 2 Remastered.
2. Abra a pasta da opção que você quer (dentro deste zip).
3. Copie a pasta ContentBaked dela para a pasta do jogo que abriu no passo 1.
   Quando o Windows perguntar se quer substituir os arquivos, diga que sim.
4. Abra o jogo.

No Mac, o INSTALAR.bat não funciona, só a instalação na mão, e não arraste a pasta ContentBaked por cima
da outra: o Finder pode apagar o que havia nela. O jeito mais seguro é pelo Terminal, que junta as duas:

1. Ache a pasta ContentBaked do jogo. Se ela não aparecer em Ver arquivos locais, clique com o botão
   direito no aplicativo do jogo e escolha Mostrar Conteúdo do Pacote.
2. Abra o Terminal, digite ditto e um espaço.
3. Arraste para a janela do Terminal a pasta ContentBaked da opção que você quer e, depois, a pasta
   ContentBaked do jogo. Nessa ordem.
4. Aperte Enter e abra o jogo.

Depois de instalar, no jogo, vá em Opções e ligue as legendas de diálogo e as legendas de arte
(esta última mostra o texto das placas e dos pôsteres). Sem elas, quase nada aparece traduzido.

Para voltar ao inglês, na Steam, botão direito no jogo > Propriedades > Arquivos instalados >
Verificar integridade dos arquivos do jogo.

Se a Steam atualizar o jogo, ela pode trazer o inglês de volta. É só copiar de novo.


Aviso
-----

Tradução de fã, sem fins comerciais e sem ligação com a 2K, a Take-Two ou os desenvolvedores.
BioShock e as marcas relacionadas pertencem aos seus donos. Para usar, é preciso ter o jogo original.
Use por sua conta. Testei no meu PC e não me responsabilizo por nada que aconteça no seu.


Para quem quiser melhorar
-------------------------

Tudo o que gera o pacote está aqui. A tradução fica em work/clean/pt/NN.jsonl, uma linha por frase
({sid, pt}); o texto de origem de cada frase está em work/clean/batches/NN_*.jsonl, com o mesmo sid.
Para corrigir uma frase, edite o pt dela. As frases iguais às do primeiro jogo estão em
work/clean/memory.jsonl. As legendas dos filmes dos plasmídeos, com os tempos, estão em
work/clean/films.jsonl.

As regras e o glossário estão em clean/brief.md e clean/terms.tsv. Os nomes da opção "nomes originais" saem de
clean/names_en.py.

Para gerar o zip de novo (Python 3.10 ou mais novo):

1. Copie da pasta do jogo, antes de instalar a tradução, Localizedint.lbf, Localizeddeu.lbf e
   ConfigINI.IBF (ficam em ContentBaked/pc) para backup/stock-2026-12-23/ContentBaked/pc/, e
   PlasmidTrainingContainer.swf e .swf.gsc (em ContentBaked/pc/FlashMovies) para
   backup/stock-2026-12-23/FlashMovies/
2. python -P -X utf8 clean/validate.py    confere marcação e regras de cada lote
3. python -P -X utf8 clean/build.py --test    confere se os arquivos são remontados sem perda
4. python -P -X utf8 clean/package.py     gera work/clean/dist/BioShock-2-Remastered-PTBR.zip

Não rode source.py nem batches.py de novo: eles renumeram as frases e desalinham as traduções. Eles
ficam aqui, com tools/packages_en.py e tools/upk.py, para mostrar como a origem foi extraída.
