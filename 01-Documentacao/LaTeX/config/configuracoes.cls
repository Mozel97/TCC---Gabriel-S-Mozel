% =========================================================
% IDENTIFICAÇÃO DA CLASSE E CLASSE BASE
% =========================================================

% Formato LaTeX exigido pela classe
\NeedsTeXFormat{LaTeX2e}

% Identificação da classe
\ProvidesClass{config/configuracoes}[2026/05/21 v1.0
	Template ENG03131 UFRGS -- Rafael Campos Pereira e Augusto Arrojo de Deus adaptado de Template Monografia TCC - Eng. CCA UFRGS por Emílio Cantu, Alexandre Heinen e Maria Kopacek. Submetido por Luiz Frederico Villalobos.]

% Classe base
\LoadClass[12pt,a4paper,oneside,fleqn]{article} % twoside permite que páginas pares e ímpares sejam diferentes

% =========================================================
% CONFIGURAÇÃO DE IDIOMAS E TRADUÇÕES
% =========================================================
\RequirePackage[brazilian, english]{babel}

\DeclareOption{ingles}{
	\AtEndOfClass{\main@language{english}}
	% Títulos em inglês
	\newcommand{\folhaderostoname}{Cover Sheet}
	\newcommand{\epigraphname}{Epigraph}
	\newcommand{\dedicatorianame}{Acknowledgments}
	\newcommand{\errataname}{Erratum}
	\newcommand{\agradecimentosname}{Acknowledgments}
	\newcommand{\anexoname}{ANNEX}
	\newcommand{\anexosname}{Annexes}
	\newcommand{\apendicename}{APPENDIX}
	\newcommand{\apendicesname}{Appendixes}
	\newcommand{\referenciasname}{References}
	\newcommand{\autorname}{Author}
	\newcommand{\orientadorname}{Advisor}
	\newcommand{\coorientadorname}{Co-adviser}
	\newcommand{\folhadeaprovacaoname}{Folha de Aprova\c{c}\~ao}
	\newcommand{\resumoname}{Abstract}
	\newcommand{\myabstractname}{Resumo}
	\newcommand{\listadesiglasname}{List of Abbreviations}
	\newcommand{\listadesimbolosname}{List of Symbols}
	\newcommand{\fontename}{Source}
	\newcommand{\notaname}{Note}
}

\DeclareOption{portugues}{
	\AtEndOfClass{\main@language{brazilian}}
	% Títulos em português
	\newcommand{\fontename}{Fonte}
	\newcommand{\notaname}{Nota}
	\newcommand{\autorname}{Autor}
	\newcommand{\orientadorname}{Orientador}
	\newcommand{\coorientadorname}{Coorientador}
	\newcommand{\folhaderostoname}{Folha de Rosto}
	\newcommand{\folhadeaprovacaoname}{Folha de Aprova\c{c}\~ao}
	\newcommand{\dedicatorianame}{Dedicat\'oria}
	\newcommand{\errataname}{Errata}
	\newcommand{\agradecimentosname}{Agradecimentos}
	\newcommand{\epigraphname}{Ep\'igrafe}
	\newcommand{\resumoname}{Resumo}
	\newcommand{\myabstractname}{Abstract}
	\newcommand{\listadesiglasname}{Lista de Abreviaturas e Siglas}
	\newcommand{\listadesimbolosname}{Lista de S\'imbolos}
	\newcommand{\referenciasname}{Refer\^encias}
	\newcommand{\apendicename}{AP\^ENDICE}
	\newcommand{\apendicesname}{Ap\^endices}
	\newcommand{\anexoname}{ANEXO}
	\newcommand{\anexosname}{Anexos}
}

\ProcessOptions\relax

% =========================================================
% PACOTES UTILIZADOS
% =========================================================

%------------------------------
% Idioma, codificação e fontes
%------------------------------
\PassOptionsToPackage{fleqn}{amsmath}
\RequirePackage{newtxmath} % Símbolos matemáticos compatíveis com a família Times
\RequirePackage[no-math]{fontspec}
\setmainfont{Times New Roman}
\RequirePackage[protrusion=true,expansion=false]{microtype}



%------------------------------
% Pacotes matemáticos
%------------------------------
\RequirePackage{amsmath}  % Permite escrever equações mais complexas e bem formatadas
\RequirePackage{amsfonts} % Adiciona tipos de letras especiais usadas em matemática


%------------------------------
% Margens e dimensões da página
%------------------------------
\RequirePackage[
	a4paper,
	top=3cm,
	bottom=2cm,
	left=3cm,
	right=2cm,
	headheight=14.5pt,
	headsep=0pt,
	footskip=14.5pt % Distância do texto ao rodapé
]{geometry}


%------------------------------
% Layout e espaçamento
%------------------------------
\RequirePackage{setspace}    % Permite controlar o espaçamento entre linhas do documento
\RequirePackage{indentfirst} % Aplica recuo também no primeiro parágrafo após títulos


%------------------------------
% Personalização de título, cabeçalho, rodapé e sumário
%------------------------------
\RequirePackage{titlesec}    % Permite personalizar a aparência e o espaçamento de seções e subseções
\RequirePackage{fancyhdr}    % Permite personalizar cabeçalhos e rodapés
\RequirePackage{tocloft}     % Permite personalizar a aparência do sumário e das listas


%------------------------------
% Figuras, tabelas e legendas
%------------------------------
\RequirePackage{graphicx}          % Permite inserir imagens no documento
\RequirePackage[skip=1ex]{caption} % Permite personalizar legendas e define um pequeno espaço entre figura/tabela e legenda
\RequirePackage{booktabs}          % Melhora a aparência de tabelas com linhas mais limpas e profissionais
\RequirePackage{longtable}         % Permite criar tabelas que continuam em mais de uma página
\RequirePackage{array}             % Dá mais controle sobre o formato das colunas das tabelas
\RequirePackage{float}			   % Permite usar [H] para posicionar figuras e tabelas exatamente onde foram inseridas
\newcolumntype{C}[1]{>{\centering\arraybackslash}m{#1}}
\newcolumntype{L}[1]{>{\raggedright\arraybackslash}p{#1}} % Texto alinhado à esquerda, sem espaços esticados
\AtBeginEnvironment{tabular}{\setlength{\arrayrulewidth}{0.5pt}\setlength{\tabcolsep}{3.5pt}\renewcommand{\arraystretch}{1}}
\graphicspath{{0-figuras/}}        % Define o diretório padrão para as figuras


%------------------------------
% Links e referências clicáveis
%------------------------------
\PassOptionsToPackage{hyphens}{url} % Permite que URLs longas quebrem linha também nos hífens
\RequirePackage[hyphens]{url}       % Permite escrever links e quebrar URLs longas em linhas, inclusive nos hífens
\RequirePackage{hyperref}           % Cria links clicáveis no PDF, como sumário, referências, citações e URLs


%------------------------------
% Bibliografia
%------------------------------
\RequirePackage[alf]{abntex2cite}  % Configura citações e referências no padrão ABNT autor-data

%------------------------------
% Glossários e nomenclatura
%------------------------------
% O datatool serve apenas de suporte ao glossário; não usamos localização de dados.
\PassOptionsToPackage{nolocale}{datatool-base}
\RequirePackage[acronyms, nogroupskip, style=super, nonumberlist]{glossaries} % Cria glossários e listas de siglas/símbolos


%------------------------------
% Ferramentas internas para lógica da classe
%------------------------------
\RequirePackage{etoolbox} % Permite criar condições, booleanos e alterar comandos internos da classe


%------------------------------
% Manipulação de textos
%------------------------------
\RequirePackage{xstring} % Permite separar e manipular textos, como nome e sobrenome do autor


%------------------------------
% Controle de páginas
%------------------------------
\RequirePackage{lastpage} % Permite referenciar a última página do documento com \pageref{LastPage}


%------------------------------
% Texto de exemplo para testes
%------------------------------
\RequirePackage{lipsum} % Gera texto falso para testar layout; pode ser removido na versão final se não for usado


%------------------------------
% Diagramas e fluxogramas
%------------------------------
\RequirePackage{tikz}
\usetikzlibrary{arrows.meta, positioning, shapes.geometric}


%------------------------------
% Diagrama de Gantt
%------------------------------
\RequirePackage{pgfgantt}
\RequirePackage{xcolor}


% =========================================================
% CONFIGURAÇÕES GLOBAIS DO DOCUMENTO
% =========================================================
\makeatletter % Permite acessar e definir comandos internos do LaTeX que usam @ no nome.

\patchcmd{\@tracklang@warn@nodata}{\PackageWarning}{\PackageInfo}{}{} % Reduz aviso do tracklang para informação


%------------------------------
% Geometria da página
%------------------------------
% Configurada no carregamento do pacote geometry.


%------------------------------
% Espaçamento e indentação
%------------------------------
\AtBeginDocument{\singlespacing} % Garante que o documento use espaçamento simples ao iniciar
\setstretch{1}                   % Mantém o espaçamento entre linhas no valor simples
\setlength{\parskip}{0pt}        % Evita espaçamento vertical extra entre parágrafos
\setlength{\parindent}{1cm}   % Define o recuo padrão da primeira linha dos parágrafos


%------------------------------
% Sumário
%------------------------------
\setlength{\cftbeforesecskip}{2pt}          % Define um pequeno espaço vertical entre seções no sumário
\renewcommand{\cftsecfont}{\normalfont}     % Faz os títulos das seções aparecerem com fonte normal no sumário
\renewcommand{\cftsecpagefont}{\normalfont} % Faz os números das páginas das seções aparecerem com fonte normal no sumário

% Faz as seções primárias aparecerem em uppercase no sumário.
\let\sumarioupper@oldl@section\l@section
\renewcommand{\l@section}[2]{%
	\sumarioupper@oldl@section{\MakeUppercase{#1}}{#2}%
}

%------------------------------
% Formatação de seções
%------------------------------
% Fonte de referência: Modelo TCC Mecanica RELATORIO-2026-2.docx.
% O modelo usa um espaço de texto após a numeração, não 1em.
\titleformat{\section}
{\normalfont\normalsize\bfseries}
{\thesection.}{\fontdimen2\font}{\MakeUppercase}
\titleformat{\subsection}
{\normalfont\normalsize}
{\thesubsection.}{\fontdimen2\font}{\MakeUppercase}
\titleformat{\subsubsection}
{\normalfont\normalsize}
{\thesubsubsection.}{\fontdimen2\font}{}
\titleformat{\paragraph}
{\normalfont\normalsize}
{\theparagraph.}{\fontdimen2\font}{}
\titlespacing{\section}{0pt}{\baselineskip}{\baselineskip}
\titlespacing{\subsection}{0pt}{\baselineskip}{\baselineskip}
\titlespacing{\subsubsection}{0pt}{\baselineskip}{\baselineskip}
\titlespacing{\paragraph}{0pt}{\baselineskip}{\baselineskip}


%------------------------------
% Cabeçalhos e rodapés
%------------------------------
\setlength{\headheight}{14.5pt} % Define altura mínima do cabeçalho para evitar avisos do fancyhdr

\fancypagestyle{pre-texto}{
	\fancyhf{}                         % Limpa cabeçalhos e rodapés
	\fancyhead{}                       % Garante cabeçalho vazio
	\fancyfoot[C]{\raisebox{14.5pt}[0pt][0pt]{\normalfont\normalsize\thepage}}            % Coloca número da página no rodapé centralizado
	\renewcommand{\headrulewidth}{0pt} % Remove linha do cabeçalho
	\renewcommand{\footrulewidth}{0pt} % Remove linha do rodapé
}

\fancypagestyle{textual}{
	\fancyhf{}                         % Limpa cabeçalhos e rodapés
	% header3.xml do DOCX: alinhamento à direita com recuo de 360 twips (0,635 cm).
	\fancyhead[R]{\normalfont\normalsize\thepage\hspace*{0.635cm}}            % Coloca número da página no cabeçalho à direita
	\renewcommand{\headrulewidth}{0pt} % Remove linha do cabeçalho
}

\fancypagestyle{plain}{
	\fancyhf{}                         % Limpa cabeçalhos e rodapés
	\fancyhead{}                       % Garante cabeçalho vazio
	\fancyfoot[C]{\raisebox{14.5pt}[0pt][0pt]{\normalfont\normalsize\thepage}}            % Coloca número da página no rodapé centralizado
	\renewcommand{\headrulewidth}{0pt} % Remove linha do cabeçalho
	\renewcommand{\footrulewidth}{0pt} % Remove linha do rodapé
}


%------------------------------
% Comportamento de floats
%------------------------------
\def\fps@figure{!h}                     % Tenta posicionar figuras exatamente no local onde foram inseridas
\def\fps@table{!h}                      % Tenta posicionar tabelas exatamente no local onde foram inseridas
\g@addto@macro\@floatboxreset\centering % Centraliza automaticamente o conteúdo de figuras e tabelas


%------------------------------
% Espaçamento de equações
%------------------------------
\AtBeginDocument{\setlength{\mathindent}{0pt}}
\g@addto@macro\normalsize{%
    \setlength\abovedisplayskip{\baselineskip}
    \setlength\belowdisplayskip{\baselineskip}
    \setlength\abovedisplayshortskip{\baselineskip}
    \setlength\belowdisplayshortskip{\baselineskip}
}


%------------------------------
% Links e referências clicáveis
%------------------------------
\hypersetup{
	colorlinks=true, % Links como texto colorido, sem caixas ao redor
	linkcolor=black, % Links internos, como sumário e referências, em preto
	citecolor=black, % Citações bibliográficas em preto
	urlcolor=black   % Links de sites em preto
}


%------------------------------
% Bibliografia
%------------------------------
\bibliographystyle{abntex2-alf} % Define o estilo da lista final de referências no padrão ABNT autor-data


%------------------------------
% Legendas
%------------------------------
\captionsetup{font=footnotesize,labelfont=normalfont,textfont=normalfont,skip=0pt}
\captionsetup[figure]{
	labelsep=endash,          % Usa espaço entre o nome da figura e o texto da legenda
	justification=centering, % Centraliza o texto da legenda
	singlelinecheck=false    % Mantém a configuração de alinhamento mesmo em legendas de uma linha
}

\captionsetup[table]{
	position=top,            % Legenda acima da tabela (figuras: legenda abaixo)
	justification=centering,
	singlelinecheck=false,
	labelsep=endash % Usa espaço entre o nome da tabela e o texto da legenda
}


% =========================================================
% COMANDOS DE METADADOS DO DOCUMENTO
% =========================================================

% \universidade
\newcommand*{\universidade}[1]{\gdef\@universidade{#1}}
\newcommand*{\@universidade}{\string\universidade}

% \universidadeEN
\newcommand*{\universidadeEN}[1]{\gdef\@universidadeEN{#1}}
\newcommand*{\@universidadeEN}{\string\universidadeEN}

% \departamento
\newcommand*{\departamento}[1]{\gdef\@departamento{#1}}
\newcommand*{\@departamento}{\string\departamento}

% \curso
\newcommand*{\curso}[1]{\gdef\@curso{#1}}
\newcommand*{\@curso}{\string\curso}

% \cursoEN
\newcommand*{\cursoEN}[1]{\gdef\@cursoEN{#1}}
\newcommand*{\@cursoEN}{\string\cursoEN}

% \disciplina
\newcommand*{\disciplina}[1]{\gdef\@disciplina{#1}}
\newcommand*{\@disciplina}{\string\disciplina}

% \disciplinaEN
\newcommand*{\disciplinaEN}[1]{\gdef\@disciplinaEN{#1}}
\newcommand*{\@disciplinaEN}{\string\disciplinaEN}

% \codigodisciplina
\newcommand*{\codigodisciplina}[1]{\gdef\@codigodisciplina{#1}}
\newcommand*{\@codigodisciplina}{\string\codigodisciplina}

% \titleEN
\newcommand{\@titleEN}{}
\newcommand{\titleEN}[1]{\renewcommand{\@titleEN}{#1}}

% \shortTitle
\newcommand*{\shortTitle}[1]{\gdef\@shortTitle{#1}}
\newcommand*{\@shortTitle}{}

% \orientador
\newcommand*{\orientador}[1]{\gdef\@orientador{#1}}
\newcommand*{\@orientador}{\string\orientador}

% \coorientador
\newcommand*{\coorientador}[1]{\gdef\@coorientador{#1}}
\newcommand*{\@coorientador}{}

% \areadeconcentracao
\newcommand*{\areadeconcentracao}[1]{\gdef\@areadeconcentracao{#1}}
\newcommand*{\@areadeconcentracao}{\string\areadeconcentracao}

% \setano
\newcommand{\@ano}{\the\year}
\newcommand{\ano}{\@ano}
\newcommand{\setano}[1]{\renewcommand{\@ano}{#1}}

% \cidade
\newcommand*{\cidade}[1]{\gdef\@cidade{#1}}
\newcommand*{\@cidade}{\string\cidade}

% =========================================================
% COMANDOS DE CONTEÚDO TEXTUAL
% =========================================================
% Metadados das páginas de catalogação e aprovação.
\newcommand{\@arquivofichacatalografica}{}
\newcommand{\fichacatalografica}[1]{\gdef\@arquivofichacatalografica{#1}}
\newcommand{\@coordenadorcurso}{}
\newcommand{\coordenadorcurso}[1]{\gdef\@coordenadorcurso{#1}}
\newcommand{\@membrobancaum}{}
\newcommand{\membrobancaum}[1]{\gdef\@membrobancaum{#1}}
\newcommand{\@membrobancadois}{}
\newcommand{\membrobancadois}[1]{\gdef\@membrobancadois{#1}}
\newcommand{\@membrobancatres}{}
\newcommand{\membrobancatres}[1]{\gdef\@membrobancatres{#1}}
% Quarto membro opcional: vazio, a linha não é impressa.
\newcommand{\@membrobancaquatro}{}
\newcommand{\membrobancaquatro}[1]{\gdef\@membrobancaquatro{#1}}
\newcommand{\@dataaprovacao}{}
\newcommand{\dataaprovacao}[1]{\gdef\@dataaprovacao{#1}}

% \agradecimentos
\newbool{agradecimentodefinido}
\newcommand{\textodeagradecimento}{}
\newcommand{\agradecimentos}[1]{%
	\booltrue{agradecimentodefinido}
	\renewcommand{\textodeagradecimento}{#1}
}

% \resumo
\newbool{resumodefinido}
\newcommand{\textoderesumo}{Tudo resumido.}
\newcommand{\resumo}[1]{%
	\booltrue{resumodefinido}
	\renewcommand{\textoderesumo}{#1}
}

% \myabstract
\newbool{abstractdefinido}
\newcommand{\textodeabstract}{Abstract.}
\newcommand{\myabstract}[1]{%
	\booltrue{abstractdefinido}
	\renewcommand{\textodeabstract}{#1}
}

% \setpalavraschave
\newcommand{\palavraschave}{palavra-chave 1, palavra-chave 2}
\newcommand{\setpalavraschave}[1]{\renewcommand{\palavraschave}{#1}}

% \setkeywords
\newcommand{\keywords}{keyword 1, keyword 2}
\newcommand{\setkeywords}[1]{\renewcommand{\keywords}{#1}}

% =========================================================
% AMBIENTES PERSONALIZADOS
% =========================================================

% secaoagradecimentos
\newenvironment{secaoagradecimentos}[1][\agradecimentosname]
{
	\section*{\MakeUppercase{\agradecimentosname}}
	\addcontentsline{toc}{section}{\agradecimentosname}
}{}


% secaoresumo
\newenvironment{secaoresumo}[1][\resumoname]{
	%\section*{}
	\phantomsection
	\addcontentsline{toc}{section}{\resumoname}
}{}

% secaoabstract
\newenvironment{secaoabstract}[1][\myabstractname]
{
	%\section*{}
	\phantomsection
	\addcontentsline{toc}{section}{\myabstractname}
}{}

% =========================================================
% LISTAS, FIGURAS, TABELAS E FONTES
% =========================================================

% \listoffigures
\renewcommand\listoffigures{
	\section*{\listfigurename}
	\addcontentsline{toc}{section}{\numberline{}\listfigurename}
	\@starttoc{lof}
}

% \listoftables
\renewcommand\listoftables{
	\section*{\listtablename}
	\addcontentsline{toc}{section}{\numberline{}\listtablename}
	\@starttoc{lot}
}

% \source
\newcommand{\source}[1]{\caption*{\fontename: {#1}}}

\newcommand{\mycomment}[1]{}


% =========================================================
% COMANDOS AUXILIARES DE REFERÊNCIA
% =========================================================
% \getfirstname
\newcommand{\getfirstname}[1]{%
	\StrBefore{#1}{ }[\tempfirstname]%
	\tempfirstname
}

% \getlastname
\newcommand{\getlastname}[1]{%
	\StrBehind{#1}{ }[\templastname]%
	\templastname
}


% =========================================================
% CAPA E ESTRUTURA PRÉ-TEXTUAL
% =========================================================
\input{dados}
\input{config/layout-capa}
\input{config/layout-catalogacao}
\input{config/layout-aprovacao}
\input{config/layout-referencias}
\input{config/layout-nomenclatura}
\input{1-pre-texto/01-agradecimentos}
\input{1-pre-texto/02-resumo}
\input{1-pre-texto/03-abstract}
\input{1-pre-texto/04-nomenclatura}

% \pretexto
\newcommand{\pretexto}{
	% Páginas iniciais obrigatórias
	\hypersetup{pageanchor=false}
	\capa

	% A capa corresponde à página i, sem número impresso, como no DOCX.
	\pagenumbering{roman}
	\hypersetup{pageanchor=true}
	\setcounter{page}{2}
	\pagestyle{pre-texto}
	\folhacatalogacao
	\folhaaprovacao

	% Agradecimentos
	\ifbool{agradecimentodefinido}{
		\begin{secaoagradecimentos}[\agradecimentosname]
			\noindent \textodeagradecimento \par
		\end{secaoagradecimentos}
		\par\vspace{2\baselineskip}
	}{}

	% DOCX: referência, duas linhas em branco, título sem negrito,
	% uma linha em branco, texto e palavras-chave, em páginas separadas.
	\ifbool{resumodefinido}{
		\clearpage
		\begin{secaoresumo}
			\normalfont\normalsize\singlespacing
			\noindent \referenciaautor \par
			\vspace{2\baselineskip}
			\noindent\MakeUppercase{\resumoname}\par
			\vspace{\baselineskip}
			\noindent \textoderesumo \par
			\vspace{\baselineskip}
			\noindent PALAVRAS-CHAVE: \palavraschave \par
		\end{secaoresumo}
		\clearpage
	}{}
	\ifbool{abstractdefinido}{
		\clearpage
		\begin{secaoabstract}
			\selectlanguage{english}
			\normalfont\normalsize\singlespacing
			\noindent \referenciaautorEN \par
			\vspace{2\baselineskip}
			\noindent\MakeUppercase{\myabstractname}\par
			\vspace{\baselineskip}
			\noindent \textodeabstract \par
			\vspace{\baselineskip}
			\noindent KEYWORDS: \keywords \par
		\end{secaoabstract}
		\clearpage
	}{}

	\clearpage
	\simboloseabreviacoes

	\mycomment{
		\clearpage
		\listoffigures
		\clearpage
		\listoftables
	}

	\clearpage
	\tableofcontents

	% Numeração 1, 2, 3... voltando à página número 1
	\clearpage
	\pagenumbering{arabic}
	\pagestyle{textual}
	\setcounter{page}{1}
	\setcounter{figure}{0}
	\setcounter{table}{0}
}

% =========================================================
% ESTRUTURA PÓS-TEXTUAL
% =========================================================
\AtBeginDocument{%
	\renewcommand{\refname}{\MakeUppercase{\referenciasname}}%
	\renewcommand{\bibname}{\MakeUppercase{\referenciasname}}%
}

% \apendices
\newcommand{\apendices}{
	%\titlespacing*{\section}{0pt}{16ex}{0ex}
	\phantomsection
	\section*{\MakeUppercase{\apendicesname}}
	\addcontentsline{toc}{section}{\MakeUppercase{\apendicesname}}
	\renewcommand{\thesubsection}{\Alph{subsection}}
	\renewcommand{\theHsubsection}{appendix.\Alph{subsection}}
	\setlength{\cftsubsecnumwidth}{6em}
	\setcounter{subsection}{0}


	% Identificação dos apêndices: A, B, C, ...
	\renewcommand{\thesubsection}{\Alph{subsection}}
	\renewcommand{\theHsubsection}{appendix.\Alph{subsection}}
	\setcounter{subsection}{0}
	\setlength{\cftsubsecnumwidth}{6em}

	% Formato do título: APÊNDICE A – Título
	\titleformat{\subsection}
	{\normalfont\normalsize}
	{\MakeUppercase{\apendicename}~\thesubsection~--}
	{\fontdimen2\font}
	{\MakeUppercase}

	% Figuras, tabelas e equações usam A.1, A.2, ...
	\renewcommand{\thefigure}{\thesubsection.\arabic{figure}}
	\renewcommand{\thetable}{\thesubsection.\arabic{table}}
	\renewcommand{\theequation}{\thesubsection.\arabic{equation}}

	% Reinicia os contadores a cada novo apêndice
	\@addtoreset{figure}{subsection}
	\@addtoreset{table}{subsection}
	\@addtoreset{equation}{subsection}

	% Hiperlinks únicos após reiniciar os contadores
	\renewcommand{\theHfigure}{appendix.\thesubsection.\arabic{figure}}
	\renewcommand{\theHtable}{appendix.\thesubsection.\arabic{table}}
	\renewcommand{\theHequation}{appendix.\thesubsection.\arabic{equation}}

	\input{3-pos-texto/02-apendices}
}

% \anexos
\newcommand{\anexos}{
	%\titlespacing*{\section}{0pt}{16ex}{0ex}
	\phantomsection
	\section*{\MakeUppercase{\anexosname}}
	\addcontentsline{toc}{section}{\MakeUppercase{\anexosname}}
	\renewcommand{\thesubsection}{\Alph{subsection}}
	\renewcommand{\theHsubsection}{appendix.\Alph{subsection}}
	\setcounter{subsection}{0}
	\input{3-pos-texto/03-anexos}
}

% \postexto
\newcommand{\postexto}{
	\clearpage
	\bibliography{3-pos-texto/01-referencias}
	\apendices
	%\anexos
}

\makeatother
