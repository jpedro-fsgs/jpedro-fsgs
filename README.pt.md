<img src="assets/header-pt.svg" width="100%" alt="João Pedro Gonçalves: infra, redes, devops, mlops, agentes, LLMs locais" />

<p align="center">
  <a href="https://www.linkedin.com/in/jpedrofsgs/"><img src="https://img.shields.io/badge/linkedin-jpedrofsgs-0b0f14?style=for-the-badge&logo=linkedin&logoColor=ff7a3d&labelColor=0b0f14" alt="LinkedIn" /></a>
  <a href="https://www.instagram.com/jpedro.fsgs/"><img src="https://img.shields.io/badge/instagram-jpedro.fsgs-0b0f14?style=for-the-badge&logo=instagram&logoColor=ff7a3d&labelColor=0b0f14" alt="Instagram" /></a>
  <a href="https://jpedro-fsgs.itch.io/"><img src="https://img.shields.io/badge/itch.io-jogos-0b0f14?style=for-the-badge&logo=itchdotio&logoColor=ff7a3d&labelColor=0b0f14" alt="itch.io" /></a>
  <a href="mailto:jpedro.fsgs@gmail.com"><img src="https://img.shields.io/badge/email-fale_comigo-0b0f14?style=for-the-badge&logo=maildotru&logoColor=ff7a3d&labelColor=0b0f14" alt="Email" /></a>
  <br/>
  <sub>🇺🇸 <a href="README.md">read in English</a></sub>
</p>

<img src="rubiks.webp" alt="Cubo mágico" width="132" align="right" />

Eu gosto da parte de baixo da pilha. Do pacote que se perde entre dois serviços, do container que sobe diferente em produção, do modelo que roda liso no notebook e engasga no servidor.

Hoje meu tempo vai para três frentes. **Infraestrutura**: Linux, redes, containers, CI/CD e deploy em nuvem. **Sistemas distribuídos**: concorrência, service discovery e mensageria. E **agentes de IA**, mas pelo lado de dentro, não o prompt bonito. Me interessa o loop por baixo: como o modelo decide qual ferramenta chamar, o que entra e sai do contexto, como perceber que ele errou e como fazer tudo isso rodar local, com modelos abertos, sem depender de uma API.

Formado em Análise e Desenvolvimento de Sistemas pela PUC Goiás, hoje em Sistemas de Informação na UFG. Nas horas vagas: ESP32 com sensores e jogos em Godot.

<br clear="right"/>

<img src="assets/now-pt.svg" width="100%" alt="Status: agentes, LLMs locais, infra, devops e firmware ativos; MLOps e sistemas distribuídos em estudo" />

<img src="assets/section-projects-pt.svg" width="100%" alt="01 projetos" />

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>⚡ <a href="https://github.com/jpedro-fsgs/aneel-rag">Agente regulatório ANEEL</a></h3>
      Um <code>FunctionAgent</code> em LlamaIndex Workflows que navega a regulação do setor elétrico. Quando encontra uma norma revogada, vai sozinho atrás da sucessora. As ferramentas têm schemas Pydantic rígidos para o modelo filtrar por situação e natureza do documento em vez de chutar, e cada sessão guarda memória própria.
      <br/><br/>
      <code>fastapi</code> <code>llamaindex</code> <code>qdrant</code> <code>docker</code>
    </td>
    <td width="50%" valign="top">
      <h3>💬 <a href="https://github.com/jpedro-fsgs/distributed-systems-chatroom">Chat pub/sub na AWS</a></h3>
      Chat em tempo real com salas, quebrado em serviços (auth, salas e worker de notificação) e ligado por pub/sub com garantia de ordem. A infra é provisionada por scripts, de security groups às tabelas: EC2, Lambda, DynamoDB, SNS, ElastiCache e API Gateway WebSocket.
      <br/><br/>
      <code>node</code> <code>aws</code> <code>docker</code> <code>websockets</code> · <a href="https://d6fhcff4usgkp.cloudfront.net/"><b>abrir →</b></a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🧭 <a href="https://github.com/jpedro-fsgs/service-discovery-demo">Service discovery com Consul</a></h3>
      Microsserviços que se encontram sem endereço fixo: registro e health checks no Consul, auth stateless com JWT, feed em Redis e <i>graceful degradation</i> ao vivo quando um serviço cai. Infra em Terraform.
      <br/><br/>
      <code>fastify</code> <code>consul</code> <code>redis</code> <code>terraform</code>
    </td>
    <td width="50%" valign="top">
      <h3>🏦 <a href="https://github.com/jpedro-fsgs/goias-fomento-bot">Assistente GoiásFomento</a></h3>
      Assistente para a agência de fomento de Goiás, com busca híbrida (semântica + BM25), rerank com fallback por timeout e respostas em streaming via SSE. Roda no Cloud Run com escala a zero e limite de memória controlado.
      <br/><br/>
      <code>python</code> <code>qdrant</code> <code>redis</code> <code>cloud run</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔒 <a href="https://github.com/jpedro-fsgs/concurrency-patterns">concurrency-patterns</a></h3>
      Produtor-consumidor com buffer circular em <b>C com pthreads</b> e em <b>Go com goroutines</b>, lado a lado. Inclui as versões com race condition e deadlock, para ver o erro acontecer.
      <br/><br/>
      <code>c</code> <code>go</code> <code>pthreads</code>
    </td>
    <td width="50%" valign="top">
      <h3>📡 <a href="https://github.com/jpedro-fsgs/esp32-monitoring-java">esp32-monitoring-java</a></h3>
      Sensores em ESP32 publicando via MQTT e um serviço Java que faz a ponte MQTT → WebSocket. Do hardware ao dashboard em tempo real, passando pelo broker.
      <br/><br/>
      <code>c++</code> <code>esp32</code> <code>mqtt</code> <code>java</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎓 <a href="https://github.com/jpedro-fsgs/matriz_curricular">Matriz Curricular UFG</a></h3>
      Grade interativa de SI e CC: bloqueia disciplinas pelos pré-requisitos e mostra quais matérias seguram mais o resto do curso.
      <br/><br/>
      <code>next.js</code> <code>react</code> <code>tailwind</code> · <a href="https://matrizcurricular.goncalvespedro.tech/"><b>abrir →</b></a>
    </td>
    <td width="50%" valign="top">
      <h3>🧙‍♀️ <a href="https://github.com/jpedro-fsgs/morgana-project">Morgana, a Égide</a></h3>
      Base defense em 2D com sobrevivência em ondas: uma maga protege a vila das criaturas da floresta.
      <br/><br/>
      <code>godot</code> <code>gdscript</code> · <a href="https://jpedro-fsgs.itch.io/morgana-a-egide"><b>jogar →</b></a>
    </td>
  </tr>
</table>

<details>
<summary><b>mais da bancada →</b></summary>
<br/>

| projeto | o que é | |
|---|---|---|
| [threads-container-atividade](https://github.com/jpedro-fsgs/threads-container-atividade) | Leitores-escritores em Go com `RWMutex`, dashboard TUI e Docker | |
| [llm_sandbox](https://github.com/jpedro-fsgs/llm_sandbox) | Classificação com Llama 3.2 rodando local via Ollama | |
| [ollama-chess](https://github.com/jpedro-fsgs/ollama-chess) | Xadrez com um LLM local comentando cada jogada ♟️ | |
| [SiCAServer](https://github.com/jpedro-fsgs/SiCAServer) | Cliente-servidor com sockets TCP para transferência de arquivos | |
| [esp32-epaper-dht-mqtt](https://github.com/jpedro-fsgs/esp32-epaper-dht-mqtt) | Estação de temperatura com tela e-paper e MQTT | |
| [geometry-engine](https://github.com/jpedro-fsgs/geometry-engine) | O mesmo motor 2D em C procedural e Java OO, com resultados idênticos | |
| [Trie View](https://github.com/jpedro-fsgs/trie_view_backend) | Uma Trie que você vê crescer, com FastAPI | [abrir](https://trieview.goncalvespedro.tech/) |
| [codice-florae](https://github.com/jpedro-fsgs/codice-florae) | Card game PvE na linguagem das flores 🌸 | [jogar](https://jpedro-fsgs.itch.io/codice-florae) |
| [task-master-v2](https://github.com/jpedro-fsgs/task-master-v2) | To-do, alarme, timer e metrônomo em Next.js | [abrir](https://taskmaster.goncalvespedro.tech/) |
| [Gerenciador de Projetos v2](https://github.com/jpedro-fsgs/Gerenciador-de-Projetos-v2-Backend) | Gestão de projetos em Spring Boot | [abrir](https://gerenciadordeprojetos.goncalvespedro.tech/) |
| [gerenciador-album-copa2026](https://github.com/jpedro-fsgs/gerenciador-album-copa2026) | Controle do álbum de figurinhas da Copa ⚽ | [abrir](https://gerenciador-album-copa2026.vercel.app) |
| [design-patterns-starship-system](https://github.com/jpedro-fsgs/design-patterns-starship-system) | Padrões de projeto aplicados a uma nave 🚀 | |

</details>

<img src="assets/section-stack-pt.svg" width="100%" alt="02 ferramentas" />

<p align="center">
  <img src="https://skillicons.dev/icons?i=linux,bash,docker,terraform,githubactions,aws,gcp,vercel&perline=8" alt="Infra e DevOps" /><br/>
  <img src="https://skillicons.dev/icons?i=py,go,java,ts,c,cpp,cs,dart&perline=8" alt="Linguagens" /><br/>
  <img src="https://skillicons.dev/icons?i=fastapi,spring,nodejs,react,nextjs,angular,postgres,redis&perline=8" alt="Frameworks e dados" /><br/>
  <img src="https://skillicons.dev/icons?i=arduino,godot,flutter,mysql,tailwind&perline=8" alt="Outros" />
</p>

<p align="center">
  <code>ollama</code> · <code>llamaindex</code> · <code>qdrant</code> · <code>consul</code> · <code>mqtt</code> · <code>websockets</code> · <code>pthreads</code> · <code>esp32</code> · <code>n8n</code>
</p>

<img src="assets/section-activity-pt.svg" width="100%" alt="03 atividade" />

<p align="center">
  <img height="160" src="https://github-readme-stats.vercel.app/api?username=jpedro-fsgs&show_icons=true&include_all_commits=true&count_private=true&hide_border=true&border_radius=14&bg_color=0b0f14&title_color=ff7a3d&icon_color=5eead4&text_color=ece6da&locale=pt-br" alt="Estatísticas" />
  <img height="160" src="https://github-readme-stats.vercel.app/api/top-langs/?username=jpedro-fsgs&layout=compact&langs_count=8&hide_border=true&border_radius=14&bg_color=0b0f14&title_color=ff7a3d&text_color=ece6da&locale=pt-br" alt="Linguagens" />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com?user=jpedro-fsgs&hide_border=true&border_radius=14&background=0b0f14&ring=ff7a3d&fire=ff7a3d&currStreakLabel=ff7a3d&sideLabels=ece6da&dates=8a93a1&currStreakNum=ece6da&sideNums=ece6da&stroke=1f2a38&locale=pt_BR" alt="Sequência" />
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake.svg" />
  <img alt="Cobra comendo o gráfico de contribuições" src="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake.svg" />
</picture>

<img src="assets/footer-pt.svg" width="100%" alt="bora conversar sobre sistemas?" />
