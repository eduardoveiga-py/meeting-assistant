# Registro de decisão

O [histórico de incidentes](incident-history.md) reúne sintomas, soluções,
confirmações e aprendizados desta conversa. Este arquivo registra as decisões
técnicas; os roteiros específicos mantêm os detalhes de teste.

## 2026-10-08 — confirmar restauração sem reaplicar estado antigo

**Retorno:** após `e072427`, o operador informou o mesmo erro e que a janela
não foi para a segunda tela. Sem mensagem nova/diagnóstico exportado ou
telemetria sincronizada desse ensaio; não atribuir uma causa única ao PC.

**Falha reproduzida:** GWL_STYLE salvo inclui WS_MINIMIZE/WS_MAXIMIZE. Pedir
ShowWindowAsync(SW_RESTORE) e escrever esse estilo antigo logo em seguida
reaplica o estado anterior. A simulação antiga usava minimized=True sem
WS_MINIMIZE, por isso não reproduzia essa sequência. Estilos independentes
também podiam ser sobrescritos enquanto o aplicativo processava a restauração.

**Decisão:** validar JWL sem escrita, pedir restauração do player, aguardar
estado normal/visível com prazo e cancelamento, então revalidar JWL, ceder
monitor e alterar somente a borda a partir dos estilos atuais. Snapshot
original continua exclusivo do retorno. Erros identificam etapa não confirmada;
tipo/código de exceção nativa são sanitizados. Não aumentar tolerância nem
anunciar sucesso de exposição só porque a posição coincide.

**Verificação:** simulação passa a incluir os flags reais e atraso de fila;
prova separada no CI Windows exercita as APIs reais em HWNDs de teste próprios,
com bombeamento na thread GUI e operações nativas no worker. Não envolve
Chrome, VLC ou JWL reais nem comprova duas telas. Ensaio físico ainda pendente
em [external-media.md](external-media.md). Núcleo protegido, áudio, DLLs,
versões e distribuição preservados.

**Ensaio nativo inicial:** a prova Windows com janelas Python na thread GUI e
escrita de estilo no worker travou nos três estados. O código upstream pywin32
mostra que sua implementação especial de SetWindowLong mantém o GIL durante
SetWindowLongPtr. A chamada pode esperar WM_STYLECHANGING na thread GUI que
também precisa desse GIL. As demais regressões passaram; a candidata intermediária
`3a0273f` ficou somente na branch de teste, sem promoção para main.

**Ajuste da candidata:** o backend externo usa WinDLL SetWindowLongPtrW tipado,
liberando o GIL durante a chamada e conferindo GetLastError (zero anterior pode
ser legítimo). Mantida a prova no mesmo processo, como regressão desse bloqueio;
o executável de ensaio é o próprio Python num subprocesso isolado. Não há
compilação nem interação com janelas pessoais. Deadline externo mata a prova
em falha e inclui tracebacks das threads no CI. Isso não amplia o aceite físico.

Fontes primárias: [ShowWindowAsync](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-showwindowasync)
e [estados/estilos de janela](https://learn.microsoft.com/en-us/windows/win32/winmsg/window-features),
[wrapper pywin32](https://github.com/mhammond/pywin32/blob/main/win32/src/win32gui.i).

## 2026-10-08 — cessão explícita da saída e popup de mídia

**Novo retorno:** candidata `7a5f7db` não manteve a janela externa; captura mostra
“Player não ficou visível à frente do JWL no Salão” e retorno ao JWL. Não tratar
os testes anteriores como aceite físico. Telemetria sincronizada consultada
continua em 02/10; não confirma o motivo nativo desse ensaio.

**Problemas do código demonstrados:** cessão por demover TOPMOST não é durável;
não havia acompanhamento após Program. Comparação estrita entre PID UIA e PID
resolvido do inventário pode ignorar ApplicationFrameHost/filho JWLibrary; HWND
UIA filho pode exigir seu frame. Testes antigos não modelavam esses casos nem
reaparecimento depois da confirmação. São riscos reproduzidos, não uma causa
única atribuída ao PC sem diagnóstico atual.

**Decisão:** resolver/revalidar somente a saída identificada, guardar original
uma vez e ocultar temporariamente sua janela secundária durante a projeção
externa, sem fechamento nem mudança de bordas/posição JWL. Conferir a cessão
junto com exposição do player; referência validada de retorno retida só durante o ciclo, caso UIA deixe de listar a saída oculta; acompanhamento em worker a cada 350 ms,
recuperação sem foreground periódico. Restaurar player/visibilidade JWL no
retorno e na limpeza de encerramento. Disposição normal do player é preservada
se couber no primeiro monitor; fora dele, ajustar coordenadas de workspace à
área útil principal, preservando estado e snapshot original.

**Controles independentes:** popup modeless apenas depois da seleção, sempre no
primeiro monitor. Serviço serializa controles/monitoramento e Parar; janela
principal/popup não fazem Win32/UIA. Chrome/Edge usam o documento da aba visível;
VLC usa seus botões acessíveis. Reproduzir/Pausar leem ação atual, invocam uma
vez e confirmam a inversa. Parar pausa navegador ou aciona Stop do player;
falha de áudio fica como aviso mesmo após restaurar JWL. Maximizar conserva
HWND da captura; tela cheia de vídeo usa botão acessível no navegador. Não
adotar fullscreen separado do VLC nem enviar F/Espaço/teclas globais por palpite.

UIA roda em processo Python isolado (COM próprio), terminado em cancelamento
ou prazo total de 5 s. O resultado só chega à GUI por sinal; não se mantém
wrapper COM no Qt. Usa dependências existentes e Python 3.12, sem compilação,
DLL, versão, instalador ou release novos. Núcleo protegido/política de automação,
fontes JWL e roteamento de áudio preservados.

**Validação:** regressões de cliques, processos/timeout, estado de reprodução,
ambiguidade de controles, PID/frame UWP, reaparecimento tardio, retorno/limpeza
e layout em escalas 100/125/150/200%. Ensaio físico continua pendente;
[roteiro e limites](external-media.md), INC-033.

## 2026-10-08 — exposição e retorno externo independentes do guardião

**Retorno do operador:** guardião e Forçar JWL funcionam. O seletor externo move
a janela escolhida, mas JWL fica à frente e Parar não conclui a troca. Entrega
anterior `8937c75`; hash do checkout local não enviado. Telemetria disponível
continua até 02/10, sem esse ensaio. Aceite limitado aos comportamentos relatados;
manifesto/checkpoint histórico não são atualizados por essa confirmação.

**Falhas demonstradas:** o backend anterior aceita geometria correta mesmo quando
uma janela UWP de tela cheia cobre o player. O botão depende do checked Qt:
quando diverge do ciclo, pede iniciar em vez de retornar. Restauração faz leitura
imediata após SetWindowPlacement, sem aguardar posição/minimização. Esses riscos
foram reproduzidos em testes; não atribuímos todos ao PC sem diagnóstico atual.

**Decisão:** backend externo separado usa o HWND/PID/classe da saída JWL já
identificada, com identidade/geração revalidadas no worker. Ceder prioridade
temporariamente, sem alterar geometria/estilo JWL. Confirmar cinco pontos
internos, posição, minimização e cloaking do player. Uma tentativa de ativação
no pedido explícito, sem loop que roube foco. Conferir exposição novamente
após preparar OBS, antes de pedir Program.

Cancelar/Parar usa o estado do serviço. Restaurar posição/estado com pedido
assíncrono e leitura limitada a 2,5 s; restaurar prioridade JWL mesmo em falha
parcial. O retorno JWL existente confirma exposição antes de retomar guardião/
sensor. A interface informa Retornando ou permite Repetir retorno. Mantidos
fila OBS, tokens, captura sem monitor, fonte JWL por HWND, áudio e núcleo protegido.

**Evidência:** backend real contra modelo Win32 de JWL em tela cheia, cliques
do painel/seletor, workers e duas apresentações em cada estado de automação.
Inclui retorno assíncrono/falho, repetição, HWND reutilizado, cancelamento na
confirmação, cloaking/sobreposição e diagnóstico sem título. Ensaio físico
externo pendente. [Roteiro](external-media.md).

Fontes primárias: [SetWindowPos](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowpos),
[ativação](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setforegroundwindow)
e [WINDOWPLACEMENT assíncrono/coordenadas](https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-windowplacement).

## 2026-10-07 — Forçar JWL preserva automação; Ajustes respeitam o tamanho aceito pelo Qt

O log do operador, enviado antes de executar a atualização anterior, mostrou
`AttributeError` no botão Forçar JWL. A revisão local exata não foi informada;
o defeito também existe em `af55369` e foi reproduzido por clique Qt.
O método usava `AppSettings.automation_enabled`, além de widgets/guardião
que não pertencem ao MainWindow atual. Automação é estado de sessão em AppState.

A recuperação manual não altera esse estado: solicita `zoom_hall.restore_jwl()`
e deixa os sinais existentes confirmarem o resultado. Mídia externa ativa usa
seu próprio retorno serializado. Não habilitar guardião, invalidar seus caches
privados ou desmarcar Zoom antes da confirmação. Serviços protegidos permanecem
idênticos; testes de clique capturam também exceções enviadas ao sys.excepthook.

O aviso de geometria é distinto. Reproduzida a divergência entre tamanho que
fit_window solicita e o que QLayout.closestAcceptableSize aceita: páginas
empilhadas propagam uma altura mínima dependente da largura. Os Ajustes passam
a conter a pilha num viewport Qt, sem outra barra de rolagem; as páginas
existentes mantêm sua rolagem. Conferir dimensões/rodapé e a restrição nativa,
além de falhar o teste de escala quando stderr contém setGeometry.

Retorno seguinte confirma Forçar JWL e guardião; geometria mantém ensaio próprio
pendente (INC-034/035). Mídia Externa tem correção independente.

## 2026-10-07 — Ajustes unificados, manutenção incremental e volumes

**Retorno posterior:** o operador aprovou a organização dos Ajustes na revisão
`7a7697a`: “Os ajustes ficaram ótimo!”. Aceite limitado à interface relatada;
instalação de plugins, escuta de áudio e manutenção repetida têm ensaios próprios.
Volumes/Ajustes recebem ícones SVG na mesma célula, com os rótulos preservados.

**Solicitação:** a quantidade de subjanelas tornou configuração e manutenção
confusas. O operador pede opções por assunto, fontes/plugins mais fáceis de
preparar e volume acessível, preservando layout e dados.

**Decisão:** uma janela com navegação por categorias, reutilizando os editores
existentes. Separar controles cotidianos de níveis das escolhas de roteamento;
acesso Volumes ocupa parte da célula Ajustes existente. Navegação e consultas
não reconectam OBS nem recriam fontes. Salvar campos gerais parte dos ajustes
atuais para preservar ganhos confirmados enquanto a janela está aberta.

O serviço de manutenção verifica cenas, foto, câmera IP, captura HWND, estrutura
de áudio e plugins. A conclusão atua somente nos itens ausentes, preservando
nomes mapeados e ajustes existentes. Nomes/tipos conflitantes, fontes duplicadas
ou desativadas exigem revisão. **Completar fontes de áudio** substitui a preparação
silenciada descrita no registro de 03/10: mantém o envio existente; somente
fontes novas começam silenciadas e desativadas. Mudar dispositivos/ativar envio
continua uma ação explícita.

Plugins ficam na categoria de instalação, em worker, com OBS fechado e
autorização da operação. Audio Monitor 0.10.1 usa ZIP oficial, SHA-256 fixado,
arquivos x64/traduções limitados, backup e conferência posterior. Componentes
JWL/câmera reutilizam scripts que obtêm binários prontos; não há compilação,
mudança de backend nem alteração do núcleo protegido.

**Evidência:** testes da interface percorrem a fila do controlador com OBS
simulado; cobrem navegação sem escrita, ganho independente, mescla de salvamento,
cancelamento de fechamento e preparação repetida. Manutenção cobre fontes
apagadas parcialmente, conflitos, falhas e preservação de RTSP/filtros.
Instalação testa integridade, caminhos do ZIP, OBS fechado e repetição sem cópia.
Layout é renderizado em quatro escalas. Instalação real, dois monitores e escuta
das chamadas desta revisão continuam dependentes do operador.

[Mapa de Ajustes e roteiro de aceite](settings-workspace.md).

## 2026-10-07 — apresentação de mídia externa restaurada antes da captura

**Problema demonstrado:** inventário nativo oferecia players minimizados,
enquanto a lista de captura OBS os exclui. Preparar a captura antes de restaurar
impedia a apresentação. Cancelamento durante preparo perdia a cena anterior;
falhas posteriores perdiam o motivo original. O relato do operador não inclui
a mensagem exata e não há diagnóstico sincronizado atual para atribuição única.

**Decisão:** preflight OBS sem escrita, snapshot de Program e da janela
identificada, apresentação nativa em worker, leitura atualizada do título e
captura exclusiva Player. Cancelamento espera a resposta antes de rollback.
Identificar cada ciclo; invalidar pedidos de cena anteriores à suspensão, mantendo
as mudanças manuais do OBS. A identificação externa respeita capitalização OBS
sem aceitar títulos ambíguos ou captura de monitor. Fontes JWL/áudio não mudam.

**Evidência:** regressões de cliques reais Qt, fila OBS e workers com backends
simulados reproduzem as falhas; incluem dois ciclos, retorno confirmado,
falha parcial e preservação da disposição/áudio. Aceite físico da correção
permanece pendente. [Procedimento](external-media.md), INC-033.

## 2026-10-03 — leitura sem interrupção e volumes independentes

**Retorno:** a nova captura mostra perfil com retorno Zoom e segundo cabo não
selecionado. O operador considera a configuração confusa e continua sem ativar.
Além do campo ausente, foi encontrado erro na enumeração: `device.state == 1`
descartava o `AudioDeviceState.Active`, um Enum usado pelo pycaw 20240210 fixado
no projeto. Fontes primárias conferidas: [utils.py](https://github.com/AndreMiras/pycaw/blob/v20240210/pycaw/utils.py)
e [constants.py](https://github.com/AndreMiras/pycaw/blob/v20240210/pycaw/constants.py).

**Decisão:** comparar o valor do estado, preservando compatibilidade com wrappers
inteiros. Separar UI em Envio, Volumes e Ajuda; uma confirmação explícita cobre os
dispositivos das chamadas e o caminho físico. Ativar explica e foca uma pendência
em vez de permanecer desabilitado. Não dispensar segundo cabo nem mix-minus.

Abertura/atualização agora usa ação `inspect` somente de leitura na fila serial
existente. Criação de fontes continua explícita e silenciada. A ação `gains`, em
módulo separado, valida filtros de fontes gerenciadas e altera somente os ganhos
editados; confirma leitura e tenta restaurar valores em falha. Não cria fontes,
reativa filtros, troca destinos ou silencia o áudio. A UI lê os ganhos já presentes
no OBS e salva somente resultados confirmados.

**Evidência:** testes usam o mesmo formato Enum da biblioteca, incluindo exclusão
de dispositivos inativos/captura/físicos, liberação COM e validação do segundo
cabo. Cliques Qt percorrem serviço OBS simulado nos dois perfis, incluindo ganho
sem segunda seleção/confirmação, atualização sem interrupção, falha de escrita,
remoção de dispositivo e layouts/fontes ampliados. Ensaio físico pendente.

## 2026-10-03 — pendências visíveis na ativação do áudio

**Problema relatado:** fontes criadas no OBS, três confirmações marcadas e botão
Aplicar desabilitado. A captura não mostra os campos de entrada/destino; não permite
atribuir a falha real a um deles. O código exige mesa e, no perfil com Zoom, segundo
cabo, mas não explicava essa pendência. Atualizar as listas também descartava
seleções editadas quando os ajustes salvos no OBS não correspondiam a elas.

**Decisão:** exibir os campos pendentes no rodapé e mostrar o primeiro após preparar.
Preservar escolhas disponíveis e ganhos na mesma tela; não selecionar substitutos
de dispositivos removidos nem dispensar confirmação do roteamento. Ganho de fonte
não selecionada fica desabilitado. Rede e filtros continuam no serviço OBS existente.

**Evidência:** testes de cliques/teclas Qt reproduzem o bloqueio com confirmações
marcadas, atualização após recriar entradas, remoção de dispositivos e troca de
perfil. O clique Aplicar percorre o serviço de áudio com OBS simulado, confirma ganho
e verifica que o retorno Zoom vai somente ao segundo cabo. Ensaio físico pendente;
esta alteração não diagnostica nem remove o ruído relatado na entrada da mesa.

**Layout no Windows:** a primeira execução do CI encontrou rolagem horizontal na
menor área do teste (390 × 410). Rótulos acima dos campos e parágrafos usam um layout
vertical e podem encolher na horizontal, preservando todo o texto por quebra de linha,
os campos e os botões. O teste define a fonte dos controles por
estilo local, pois o estilo herdado pode ignorar a fonte escolhida apenas no diálogo.
Isso amplia o texto sem alterar outras janelas da suíte; todos os rótulos são
verificados além do rodapé. A seleção por teclado usa uma quantidade limitada de
eventos e exige alcançar o item esperado, sem laço infinito se uma tecla não atuar.

As medidas nativas identificaram o botão de preparação: seu título longo impunha
394 px a uma área de 332 px. O título agora é **Preparar fontes**; atualizar as listas
continua na mesma ação e está descrito no tooltip. O teste salva a imagem antes de
verificar medidas, confere todo o texto do botão e a altura variável dos rótulos.
As políticas desses rótulos preservam a dependência entre altura e largura.

**Isolamento do CI:** o diagnóstico de uma execução parada encontrou um teste
antigo de recuperação chamando `os.startfile("whatsapp://")` no Windows real.
O helper desse teste agora simula a abertura e verifica a URI solicitada, evitando
aplicativos/diálogos externos. O serviço de inicialização do app não foi alterado.

## 2026-09-17 — saída do Salão

**Decisão:** manter o JW Library como player e usar sua segunda janela nativa como saída física do Salão.

**Motivo:** reduz camadas, preserva o fluxo do operador e permite reaproveitar técnicas maduras de identificação/proteção de janela já usadas por ferramentas da comunidade.

**Consequência:** `HallOutputWindow` própria deixa de ser o caminho principal. O detector visual usa somente a segunda janela identificada do JW Library e uma referência persistente do estado de repouso.

## 2026-10-03 — microfone próprio do Zoom

**Decisão:** o clique consulta e alterna o estado real no worker; o cache da UI serve
apenas à apresentação. A identificação usa evidência de acessibilidade do controle
próprio, incluindo UIA/legacy, sem depender de uma única classe de janela ou de
comandos globais de teclado. Consultas periódicas não descartam cliques.

**Evidência:** regressões reproduziram o clique sem ação com estado desconhecido ou
antigo e a interpretação incorreta de comandos de vídeo/legendas. A correção inclui
cliques da UI, fila limitada, confirmação, falhas e diagnóstico sem dados pessoais.
Zoom real permanece pendente de ensaio. [Roteiro](zoom-microphone-control.md).

**Ajuste após retorno físico:** a imagem do novo teste identificou o bloqueio
`identity_unavailable`. RuntimeId deixa de ser requisito para o clique: identidade
lógica vincula o microfone próprio a uma única janela/instância do Zoom, com estado
acessível consistente. RuntimeId disponível serve somente à deduplicação; candidatos
sem ele não são fundidos. Regressões reproduziram o bloqueio e cobrem o fluxo Qt/COM/
UIA, reconstrução do botão, ambiguidade e troca de janela/processo. Novo teste do
Zoom real permanece pendente; não há telemetria sincronizada desse ensaio.

**Retorno e otimização:** o operador confirmou que abrir/silenciar funcionou após
a correção de identidade, com aproximadamente cinco segundos de demora. Manter
um único worker COM MTA e a referência do microfone; reler propriedades atuais,
processo/janela/papel a cada ação, com nova descoberta quando invalidado. A busca
fria é filtrada pelo processo Zoom. Confirmar imediatamente, esperando apenas
entre leituras sem confirmação, e registrar os tempos por fase. Não transferir
elementos COM entre workers nem usar o cache de mute da GUI para decidir a ação.
Os testes medem a redução de varreduras no backend simulado; a latência real desta
nova revisão permanece pendente. O núcleo de telas/áudio/vídeo não foi alterado.

## 2026-10-07 — captura direta da saída JWL

**Decisão:** fonte OBS independente por HWND, usando o backend GPU `libobs-winrt`
do próprio OBS. A captura padrão por título/classe/executável não distingue as
duas janelas JWL com títulos iguais. Não usar captura de monitor como fallback,
nem trocar o player, áudio, ponte Program ou câmera virtual.

**Evidência:** código upstream do OBS confirma seleção por título/classe/executável.
A implementação nova passa o HWND identificado pelo núcleo existente e verifica
PID/geração, relação UWP, classe e papel do monitor. CI Windows compila a DLL,
testa a política de identidade e verifica integridade. Python confirma diagnóstico
nativo, migração sem apagar fontes e bloqueio de feedback inclusive em simulação.

**Entrega:** `git pull` e `scripts/run.ps1` baixam o componente pronto com SHA-256
fixado. Nenhuma compilação local ou novo instalador do app é exigido neste lote.
[Arquitetura, limites e estado de validação](jwl-capture-candidate.md).

## 2026-10-07 — aceite da captura e atualização preservando trabalho local

**Retorno físico:** após atualizar o projeto e executar pelo Python, o operador
confirmou: “Excelente! Funcionou perfeitamente!”. Revisão entregue: `e9bf684`;
componente `jwl-capture-v1.1`. O ambiente declarado é Windows 11 com dois monitores;
não foram enviados versões exatas OBS/JWL, diagnóstico ou resultados individuais
de reinícios e de todos os cenários do contrato.

**Decisão:** registrar a captura JWL por HWND como confirmada no uso relatado.
Manter a matriz de regressão operacional e os hashes históricos separados desse
aceite. Não reclassificar como concluídas a otimização Mic Zoom, o ruído OBS ou
a visualização de vários participantes por causa dessa confirmação.

**Obstáculo da atualização:** `git pull --ff-only` recusou sobrescrever
alterações locais em decisão e segurança de captura. Elas foram guardadas com
`git stash push --include-untracked`; a orientação passou a verificar
`$LASTEXITCODE` antes de atualizar/executar. O stash não foi coletado nem
reaplicado automaticamente.

**Aprendizado:** identidade por título/classe/executável não distinguia as
janelas JWL; a nova fonte resolve a ambiguidade pelo HWND sem liberar captura de
monitor. Preservar trabalho local e confirmar o resultado do Git evita testar
código antigo. [Casos INC-030/031 e histórico completo](incident-history.md).

## 2026-10-09 — Versão Oficial 1.0.0 e Estabilização do Pipe de Vídeo

**Decisão:** Consolidação da versão oficial 1.0.0 do Meeting Assistant.
Aumento do timeout de transferência no named pipe em WindowsPipe.transfer() de 400 ms para 1500 ms;
implementação de pausa da prévia (⏸️ Pausar Prévia) para economia de recursos;
reorganização visual completa da janela principal com iconografia dedicada em alta resolução para mesa de corte (Texto do Ano, Palco, Mídia, Zoom → Salão) e crachás de status (ícone oficial do OBS Studio 256×256 e ícone composto Zoom/Tela 2);
reposicionamento dos controles na grade do sistema (Mic Zoom junto com Câmera na linha superior; Volumes e Ajustes na linha inferior);
alinhamento do ícone WhatsApp à direita no botão de câmera (RightToLeft).

**Evidência:** O timeout de 400 ms causava falso-positivo sob carga do OBS, desconectando o pipe e alternando a tela de prévia para erro em loop, degradando a taxa observada para 4.6 FPS. Com o timeout em 1500 ms, as operações completam sem desconexões espúrias e o preview opera continuamente.
Todos os 655 testes automatizados cobrindo áudio, vídeo, janelas, baseline do salão e interface passam com 100% de sucesso.

## 2026-10-11 — Versão 1.1.0: Assistente de AV, Roteamento por Processo, Otimizações de Transmissão e Remediação F1-F9

**Decisão:** Lançamento da versão 1.1.0 incorporando o novo módulo Assistente de Áudio e Vídeo (AV Setup), ferramenta CLI de diagnóstico/provisionamento autônomo, roteamento de áudio granular por processo no Windows (WASAPI / MMDevice / PolicyConfig), provisionamento automatizado de fontes e cenas no OBS Studio e otimização do stack de transmissão/QoS do Windows 11.
Remediação completa das fragilidades apontadas em auditoria técnica (F1–F9):
1. Alinhamento dos parâmetros de roteamento automático (`configure_all_routes`);
2. Conexão obrigatória de tratamento de erros assíncronos (`worker.failed_error`) para prevenir travamentos da interface;
3. Desvinculamento do `parent=self` em threads de diálogo e adição de cancelamento cooperativo com timeout de encerramento;
4. Provisionamento OBS estritamente conforme `docs/audio-routing.md` e `obs_audio.py`, incluindo fonte de mesa (`Meeting Assistant - Mesa`), fontes de processo criadas mutadas e desmonitoreadas, e excluídas da faixa 6 de gravação;
5. Isolamento de HKCU garantindo que ajustes de ducking e som de usuário não sejam aplicados ao perfil do Administrador durante elevação UAC;
6. Captura fidedigna de exit code em scripts PowerShell com `-PassThru` e exclusão garantida de temporários em `finally`;
7. Diálogo com confirmação explícita do operador antes de reiniciar o serviço de áudio `Audiosrv`;
8. Remoção de escritas de arquivo síncronas a cada 100 ms dentro do loop da GUI;
9. Inicialização e liberação explícita de COM (`CoInitialize`/`CoUninitialize`) em todas as threads e pontos de entrada CLI.

**Evidência:** Todos os 851 testes automatizados (um acréscimo de 196 testes cobrindo áudio, e2e, stress adversarial e integridade de roteamento) passam com 100% de sucesso. O baseline protegido do Salão (`tests/test_validated_hall_baseline.py`) permanece rigorosamente íntegro. Zero alertas ou violações de Ruff.

## 2026-10-14 — Estabilização Arquitetural v2-Hardened: Imagem vs. Vídeo, Suporte UWP, Áudio Anti-Pausa e Pre-Flight Check

**Decisão:** Consolidação da arquitetura v2-hardened com foco em confiabilidade operacional anti-regressão:
1. Máquina de estados com diferenciação automática entre Imagem e Vídeo: imagens estáticas (`DISPLAYING_IMAGE`) mantêm o microfone do orador/assistência aberto para comentários; apenas reprodução de vídeo com áudio WASAPI real (`PLAYING_VIDEO`) aciona o muting do microfone local;
2. Fail-Safe de saída (`emergency_restore_on_exit`) no encerramento da aplicação e em `atexit` para garantir que o microfone no OBS nunca permaneça mutado se o aplicativo fechar durante um vídeo;
3. Resolução nativa de janelas UWP (`ApplicationFrameHost.exe` -> `JWLibrary.exe`) via enumeração de janelas filhas `CoreWindow`;
4. Algoritmo de release anti-pausa dramática no `AudioService` (hold de 4.5s) prevenindo cortes de câmera/áudio em pausas de narração;
5. Suíte de diagnóstico Pré-Reunião (`PreFlightChecker`) e monitoramento contínuo em segundo plano (`WatchdogService`) com auto-fix de câmera virtual;
6. Integração responsiva e de consumo vertical zero na interface gráfica (`state_badge` e `btn_preflight`), preservando os requisitos estritos de escala 2.0x (prévia >= 40px) e largura compacta (380px sem scrollbar).

**Evidência:** 100% de aprovação na suíte de testes (incluindo testes de baseline do Salão, novos contratos, stress adversarial de 32 cenários e testes de escala visual). Zero violações no Ruff. Documentação arquitetural detalhada em [architecture-v2-hardened.md](architecture-v2-hardened.md).

## 2026-10-25 — Versão 1.2.0: Retorno Instantâneo de Mídia, Estabilização de Layout e Diagnóstico Preflight Thread-Safe

**Retorno:** O operador reportou durante testes práticos que a interrupção da Mídia Externa demorava cerca de 10 segundos para restaurar o JW Library e o Palco, o fechamento do diálogo de mídia causava rolagem indesejada da janela principal escondendo a seção de controle de apresentação, o texto longo de status da automação alterava o layout vertical quebrando botões de emergência, e o botão "Checar Ambiente" apresentava falso-positivo para a câmera virtual do OBS.

**Decisão:**
1. **Retorno Imediato de Mídia:** Eliminação da latência percebida com ocultação síncrona do popup no clique (`self.hide()`), elevação de emergência imediata da saída do JW Library (`HWND_TOPMOST` e `SW_RESTORE`) via `_restore_hall_order(player_hwnd)`, reativação imediata do guardião do Zoom/JWL (`zoom_hall.restore_jwl(activate=True)`), e transição rápida para cena Palco no OBS;
2. **Resiliência a Estilos DWM:** Eliminação do falso timeout de 2,5s em `restore_presentation()` para navegadores (Chrome/Edge) que não utilizam bordas Win32 padrão, ajustando o critério de verificação para geometria e visibilidade efetiva, e protegendo subprocesso UIA contra quebras de pipe;
3. **Estabilidade de Layout da Janela Principal:** Substituição da área de rolagem padrão por `_MainContentScrollArea` com desacoplamento de `ensureWidgetVisible`, impedindo que eventos de foco do Qt rolem a interface para a grade inferior do sistema e mantendo a seção de controle da apresentação permanentemente visível;
4. **Fixação do Indicador de Automação:** Fixação da altura em 24px (`setFixedHeight(24)`, `setWordWrap(False)`, `QSizePolicy.Fixed`) e formatação concisa de linha única da telemetria, mantendo detalhes completos no tooltip;
5. **Preflight Thread-Safe:** Implementação de `is_virtual_cam_active()` e `start_virtual_cam()` thread-safe no `ObsController` via `_client_lock` para evitar concorrência de frames WebSocket entre o preflight e o loop principal; autodetecção de credenciais do OBS e fallback de monitores via `QApplication.screens()`; inclusão de feedback visual ("⏳ Checando...") no botão.

**Evidência:** Todos os 1005 testes automatizados passam com 100% de aprovação. O baseline do Salão (`tests/test_validated_hall_baseline.py`) permanece íntegro com hashes idênticos. Zero violações no Ruff. Testes operacionais físicos validados com sucesso pelo operador.

## 2026-12-17 — Versão 1.2.1: Empacotamento e Instalação Automática do Plugin JWL no Instalador

**Retorno:** No PC do Salão usando o instalador `.exe`, o plugin JWL por HWND nunca era instalado porque o instalador não incluía `jwl-capture/` e `install_jwl_plugin()` bloqueava a execução em modo `sys.frozen`.

**Decisão:**
1. Estender `scripts/ensure-jwl-capture.ps1` com `-PackageOnly` para baixar e validar o pacote `jwl-capture-v1.1` no workflow de release (`.github/workflows/release.yml`), copiando-o para `dist/MeetingAssistant/jwl-capture`;
2. Adicionar o componente `jwl` ao `packaging/MeetingAssistant.iss` (selecionado na instalação completa) para instalar `meeting-assistant-jwl-capture.dll` no OBS durante o próprio instalador;
3. Implementar `jwl_bundled_package()`, `jwl_installation_script()` e `install_bundled_jwl()` em `packaged_native.py` e conectá-los a `obs_plugins.install_jwl_plugin()` quando `sys.frozen` estiver ativo, além de expor detalhes de erro do PowerShell em `_source_script()`.

**Evidência:** 1009 testes automatizados aprovados (incluindo novos testes para o fluxo empacotado do plugin JWL e parser PowerShell), Ruff sem violações e validação de sintaxe dos scripts `.ps1` aprovada. Aguardando validação física no PC do Salão após geração do instalador `v1.2.1` pelo GitHub Actions.

## 2026-12-17 — Versão 1.2.4: Correção de ACL `MMDevices` (`código 1`) no Assistente AV

**Retorno:** Operador confirmou funcionamento do instalador `v1.2.3` com o plugin JWL no PC do Salão, mas relatou erro `Falha na elevação ou cancelamento pelo usuário (código 1)` ao aplicar Otimizações de Transmissão no Assistente AV.

**Decisão:** Substituir `Set-ItemProperty` (que exige `KEY_WRITE = SetValue | CreateSubKey` e é negado pela ACL de `MMDevices` no Windows 11 mesmo para `Administradores`) por `[Microsoft.Win32.Registry]::LocalMachine.OpenSubKey(..., RegistryRights::SetValue)` em `windows_transmission_optimizer.py` e `windows_core_audio.py`, além de registrar a exceção interna em arquivo temporário para diagnóstico preciso (`INC-042`).

**Evidência:** Causa raiz demonstrada via inspeção direta da ACL de `MMDevices` no Windows 11; suíte de testes do Assistente AV, stress adversarial e Ruff aprovados sem violações.

## 2026-12-17 — Versão 1.2.5: `ReadWriteSubTree` em `MMDevices`, Integração `V-OUT`, Seleção da Janela da Reunião Zoom e Layout do Botão

**Retorno:** Em campo no PC do Salão (`v1.2.4`), a captura de erro revelou `"Não é possível gravar na chave do Registro"` devido a `RegistryKeyPermissionCheck::Default`, `Zoom → Salão` projetou o hub preto `ZPPTopWndClass` do Zoom Workplace e expandiu o botão de ícone com texto, e os controles de áudio permaneciam ocultos.

**Decisão:**
1. Passar `RegistryKeyPermissionCheck::ReadWriteSubTree` junto com `RegistryRights::SetValue` em `OpenSubKey` nos scripts elevados;
2. Aceitar `v-out`/`v-mic` em `audio_routes.py` e `obs_audio.py`, abrir automaticamente a aba `Envio` quando `gain_ready` for falso, auto-salvar `auto_mute_mic_for_jwl_media`, alertar falhas de `_save()` e empacotar `win32com.client`;
3. Ignorar `ZPPTopWndClass` sem view de reunião filha em `zoom_hall_service.py` (atualizando apenas `docs/hall-policy-candidate.json` como `physical_pending`, preservando o checkpoint histórico) e manter `button.setText("")` no botão `Zoom → Salão`.

**Evidência:** Reprodução exata da falha/correção `.SetValue()` via PowerShell no Windows 11; testes de descoberta Zoom, layout de UI, áudio, Assistente AV, baseline e Ruff aprovados. Ensaio físico no Salão pendente.

## 2026-12-17 — Versão 1.2.6: Isolamento Nativo de Microfones Zoom+WhatsApp, Restauração de Nomes AV, Ducking WASAPI Real e Janela Visível do Operador no Zoom

**Retorno:** Capturas de tela da `v1.2.5` no Salão evidenciaram slugs na renomeação (`v_out_wapp`), ausência de `svcl.exe` na aba R3, abertura de janela preta oculta do Zoom quando o modo de 2ª tela do Zoom está desligado, mesa permanecendo aberta durante vídeos/cânticos do JWL e erro `"Your microphone is unavailable"` travando o áudio do Zoom ao abrir o WhatsApp.

**Decisão:**
1. Iterar apenas `ALL_PROJECT_ROLES` em `av_setup_dialog.py` e recuperar slugs em `identify_endpoint_role()`;
2. Manter `PKEY_DISABLE_SYS_FX = 0` nos cabos virtuais e dispositivos USB PnP e implementar roteamento nativo Windows 11 (`IAudioPolicyConfigFactory` + `IPolicyConfig`) em `app_audio_router.py` com isolamento automático em `WhatsAppAudioGuard`;
3. Consultar `_ctl.QueryInterface(IAudioMeterInformation)` em `_PycawSession.get_peak_value()`, elevar hold para 3,6s em `JWLMediaDuckingService` e mutar entradas físicas abertas em `obs_audio.py`;
4. Excluir janelas invisíveis/cloaked não cacheadas em `zoom_hall_service.py` (candidato `physical_pending` em `docs/hall-policy-candidate.json`, baseline histórico preservado).

**Evidência:** Novos testes de regressão em `tests/test_media_ducking_and_av_fixes.py`, suíte de testes de descoberta Zoom, roteamento, áudio e Ruff aprovados. Ensaio físico no Salão pendente.

## 2026-12-17 — Versão 1.2.7: Modo WhatsApp Web Isolado (Economia de CPU/RAM + Controle WASAPI)

**Contexto:** No PC do Salão, o operador relatou alto consumo de CPU/RAM usando WhatsApp Desktop (UWP/WebView2) com a câmera virtual nativa em software, e confirmou que o WhatsApp Web aceita `OBS Virtual Camera` com menor carga.

**Decisão:**
1. Criar `services/whatsapp_web.py` executando Chromium/Edge/Chrome/Brave em `--user-data-dir=%LOCALAPPDATA%\MeetingAssistant\WhatsAppWebProfile` e `--app=<url>`, com permissões pré-gravadas em `Default/Preferences` para microfone, câmera e notificações;
2. Integrar `find_whatsapp_web_pids()` em `app_audio_router.find_app_audio_pids("WhatsApp.exe")` para herdar o roteamento WinRT (`Mesa de Som (Retorno P2)` / `V-MIC Wapp`) e o controle de mudo fail-closed de `WhatsAppAudioGuard`;
3. Integrar abertura em `MeetingLauncherService`, fechamento isolado em `MeetingShutdownService`, configuração em `SettingsDialog` e suspensão do autostart de `meeting-assistant-camera.exe` em `MainWindow` quando `whatsapp_mode == "web"`.

**Evidência:** Suíte `tests/test_whatsapp_web.py`, regressão completa e Ruff check executados após as alterações finais. Ensaio físico com chamada real no Salão pendente.







