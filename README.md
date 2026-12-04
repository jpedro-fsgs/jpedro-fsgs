<img src="assets/header-en.svg" width="100%" alt="João Pedro Gonçalves: infra, networking, devops, mlops, agents, local LLMs" />

<p align="center">
  <a href="https://www.linkedin.com/in/jpedrofsgs/"><img src="https://img.shields.io/badge/linkedin-jpedrofsgs-0b0f14?style=for-the-badge&logo=linkedin&logoColor=ff7a3d&labelColor=0b0f14" alt="LinkedIn" /></a>
  <a href="https://www.instagram.com/jpedro.fsgs/"><img src="https://img.shields.io/badge/instagram-jpedro.fsgs-0b0f14?style=for-the-badge&logo=instagram&logoColor=ff7a3d&labelColor=0b0f14" alt="Instagram" /></a>
  <a href="https://jpedro-fsgs.itch.io/"><img src="https://img.shields.io/badge/itch.io-games-0b0f14?style=for-the-badge&logo=itchdotio&logoColor=ff7a3d&labelColor=0b0f14" alt="itch.io" /></a>
  <a href="mailto:jpedro.fsgs@gmail.com"><img src="https://img.shields.io/badge/email-say_hi-0b0f14?style=for-the-badge&logo=maildotru&logoColor=ff7a3d&labelColor=0b0f14" alt="Email" /></a>
  <br/>
  <sub>🇧🇷 <a href="README.pt.md">leia em português</a></sub>
</p>

<img src="rubiks.webp" alt="Rubik's cube" width="132" align="right" />

I like the bottom of the stack. The packet that gets lost between two services, the container that boots differently in production, the model that runs smoothly on a laptop and chokes on the server.

These days my time goes to three fronts. **Infrastructure**: Linux, networking, containers, CI/CD and cloud deploys. **Distributed systems**: concurrency, service discovery and messaging. And **AI agents**, from the inside rather than the pretty prompt. I care about the loop underneath: how the model decides which tool to call, what goes in and out of the context, how to notice it got something wrong, and how to make all of it run locally on open models without depending on an API.

Degree in Systems Analysis and Development from PUC Goiás, now studying Information Systems at UFG. On the side: ESP32s with sensors and games in Godot.

<br clear="right"/>

<img src="assets/now-en.svg" width="100%" alt="Status: agents, local LLMs, infra, devops and firmware active; MLOps and distributed systems being learned" />

<img src="assets/section-projects-en.svg" width="100%" alt="01 projects" />

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>⚡ <a href="https://github.com/jpedro-fsgs/aneel-rag">ANEEL regulatory agent</a></h3>
      A <code>FunctionAgent</code> on LlamaIndex Workflows that navigates Brazil's electricity regulation. When it hits a revoked rule, it goes after the successor on its own. Tools have strict Pydantic schemas so the model filters by status and document type instead of guessing, and each session keeps its own memory.
      <br/><br/>
      <code>fastapi</code> <code>llamaindex</code> <code>qdrant</code> <code>docker</code>
    </td>
    <td width="50%" valign="top">
      <h3>💬 <a href="https://github.com/jpedro-fsgs/distributed-systems-chatroom">Pub/sub chat on AWS</a></h3>
      Real-time chat rooms split into services (auth, rooms and a notification worker) and wired through pub/sub with ordering guarantees. Infra is provisioned by scripts, from security groups to tables: EC2, Lambda, DynamoDB, SNS, ElastiCache and API Gateway WebSocket.
      <br/><br/>
      <code>node</code> <code>aws</code> <code>docker</code> <code>websockets</code> · <a href="https://d6fhcff4usgkp.cloudfront.net/"><b>open →</b></a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🧭 <a href="https://github.com/jpedro-fsgs/service-discovery-demo">Service discovery with Consul</a></h3>
      Microservices that find each other with no fixed addresses: Consul registry and health checks, stateless JWT auth, a Redis-backed feed, and live <i>graceful degradation</i> when a service dies. Infra in Terraform.
      <br/><br/>
      <code>fastify</code> <code>consul</code> <code>redis</code> <code>terraform</code>
    </td>
    <td width="50%" valign="top">
      <h3>🏦 <a href="https://github.com/jpedro-fsgs/goias-fomento-bot">GoiásFomento assistant</a></h3>
      Assistant for Goiás's state development agency, with hybrid search (semantic + BM25), reranking with a timeout fallback, and answers streamed over SSE. Runs on Cloud Run, scaling to zero under a controlled memory ceiling.
      <br/><br/>
      <code>python</code> <code>qdrant</code> <code>redis</code> <code>cloud run</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔒 <a href="https://github.com/jpedro-fsgs/concurrency-patterns">concurrency-patterns</a></h3>
      Producer-consumer with a ring buffer in <b>C with pthreads</b> and <b>Go with goroutines</b>, side by side. Includes the race-condition and deadlock versions, so you can watch it break.
      <br/><br/>
      <code>c</code> <code>go</code> <code>pthreads</code>
    </td>
    <td width="50%" valign="top">
      <h3>📡 <a href="https://github.com/jpedro-fsgs/esp32-monitoring-java">esp32-monitoring-java</a></h3>
      ESP32 sensors publishing over MQTT and a Java service bridging MQTT → WebSocket. From hardware to a real-time dashboard, through the broker.
      <br/><br/>
      <code>c++</code> <code>esp32</code> <code>mqtt</code> <code>java</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎓 <a href="https://github.com/jpedro-fsgs/matriz_curricular">UFG Curriculum Tracker</a></h3>
      Interactive curriculum for UFG's IS and CS programs: locks courses behind their prerequisites and shows which ones hold up the rest of the degree.
      <br/><br/>
      <code>next.js</code> <code>react</code> <code>tailwind</code> · <a href="https://matrizcurricular.goncalvespedro.tech/"><b>open →</b></a>
    </td>
    <td width="50%" valign="top">
      <h3>🧙‍♀️ <a href="https://github.com/jpedro-fsgs/morgana-project">Morgana, a Égide</a></h3>
      2D base defense and wave survival: a mage protects her village from the creatures of the dark forest.
      <br/><br/>
      <code>godot</code> <code>gdscript</code> · <a href="https://jpedro-fsgs.itch.io/morgana-a-egide"><b>play →</b></a>
    </td>
  </tr>
</table>

<details>
<summary><b>more from the workbench →</b></summary>
<br/>

| project | what it is | |
|---|---|---|
| [threads-container-atividade](https://github.com/jpedro-fsgs/threads-container-atividade) | Readers-writers in Go with `RWMutex`, a TUI dashboard and Docker | |
| [llm_sandbox](https://github.com/jpedro-fsgs/llm_sandbox) | Classification with Llama 3.2 running locally on Ollama | |
| [ollama-chess](https://github.com/jpedro-fsgs/ollama-chess) | Chess with a local LLM commenting every move ♟️ | |
| [SiCAServer](https://github.com/jpedro-fsgs/SiCAServer) | Client-server file transfer over raw TCP sockets | |
| [esp32-epaper-dht-mqtt](https://github.com/jpedro-fsgs/esp32-epaper-dht-mqtt) | Temperature station with an e-paper display and MQTT | |
| [geometry-engine](https://github.com/jpedro-fsgs/geometry-engine) | The same 2D engine in procedural C and OO Java, identical results | |
| [Trie View](https://github.com/jpedro-fsgs/trie_view_backend) | A trie you can watch grow, on FastAPI | [open](https://trieview.goncalvespedro.tech/) |
| [codice-florae](https://github.com/jpedro-fsgs/codice-florae) | PvE card game in the language of flowers 🌸 | [play](https://jpedro-fsgs.itch.io/codice-florae) |
| [task-master-v2](https://github.com/jpedro-fsgs/task-master-v2) | To-do, alarm, timer and metronome in Next.js | [open](https://taskmaster.goncalvespedro.tech/) |
| [Project Manager v2](https://github.com/jpedro-fsgs/Gerenciador-de-Projetos-v2-Backend) | Project management in Spring Boot | [open](https://gerenciadordeprojetos.goncalvespedro.tech/) |
| [gerenciador-album-copa2026](https://github.com/jpedro-fsgs/gerenciador-album-copa2026) | 2026 World Cup sticker album tracker ⚽ | [open](https://gerenciador-album-copa2026.vercel.app) |
| [design-patterns-starship-system](https://github.com/jpedro-fsgs/design-patterns-starship-system) | Design patterns applied to a starship 🚀 | |

</details>

<img src="assets/section-stack-en.svg" width="100%" alt="02 toolbox" />

<p align="center">
  <img src="https://skillicons.dev/icons?i=linux,bash,docker,terraform,githubactions,aws,gcp,vercel&perline=8" alt="Infra and DevOps" /><br/>
  <img src="https://skillicons.dev/icons?i=py,go,java,ts,c,cpp,cs,dart&perline=8" alt="Languages" /><br/>
  <img src="https://skillicons.dev/icons?i=fastapi,spring,nodejs,react,nextjs,angular,postgres,redis&perline=8" alt="Frameworks and data" /><br/>
  <img src="https://skillicons.dev/icons?i=arduino,godot,flutter,mysql,tailwind&perline=8" alt="Other" />
</p>

<p align="center">
  <code>ollama</code> · <code>llamaindex</code> · <code>qdrant</code> · <code>consul</code> · <code>mqtt</code> · <code>websockets</code> · <code>pthreads</code> · <code>esp32</code> · <code>n8n</code>
</p>

<img src="assets/section-activity-en.svg" width="100%" alt="03 activity" />

<p align="center">
  <img height="160" src="https://github-readme-stats.vercel.app/api?username=jpedro-fsgs&show_icons=true&include_all_commits=true&count_private=true&hide_border=true&border_radius=14&bg_color=0b0f14&title_color=ff7a3d&icon_color=5eead4&text_color=ece6da" alt="GitHub stats" />
  <img height="160" src="https://github-readme-stats.vercel.app/api/top-langs/?username=jpedro-fsgs&layout=compact&langs_count=8&hide_border=true&border_radius=14&bg_color=0b0f14&title_color=ff7a3d&text_color=ece6da" alt="Top languages" />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com?user=jpedro-fsgs&hide_border=true&border_radius=14&background=0b0f14&ring=ff7a3d&fire=ff7a3d&currStreakLabel=ff7a3d&sideLabels=ece6da&dates=8a93a1&currStreakNum=ece6da&sideNums=ece6da&stroke=1f2a38" alt="Contribution streak" />
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake.svg" />
  <img alt="Snake eating the contribution graph" src="https://raw.githubusercontent.com/jpedro-fsgs/jpedro-fsgs/output/github-snake.svg" />
</picture>

<<<<<<< HEAD
<img src="assets/footer-en.svg" width="100%" alt="let's talk systems?" />
=======
---

## 🎬 Recently watched

<sub>Straight from my <a href="https://letterboxd.com/MyouiYoo/">Letterboxd</a>, updated automatically.</sub>

<!-- LETTERBOXD:START -->
<table>
  <tr>
    <td align="center" valign="top"><a href="https://letterboxd.com/myouiyoo/film/la-la-land/2/"><img src="https://a.ltrbxd.com/resized/film-poster/2/4/0/3/4/4/240344-la-la-land-0-600-0-900-crop.jpg?v=053670ff84" width="110" alt="La La Land (2016)" title="La La Land (2016)" /><br/><sub>La La Land</sub></a><br/><sub>★★★★★ ♥</sub></td>
    <td align="center" valign="top"><a href="https://letterboxd.com/myouiyoo/film/no-other-choice-2025/"><img src="https://a.ltrbxd.com/resized/film-poster/5/6/5/9/5/2/565952-no-other-choice-2025-0-600-0-900-crop.jpg?v=87ef42b9f5" width="110" alt="No Other Choice (2025)" title="No Other Choice (2025)" /><br/><sub>No Other Choice</sub></a><br/><sub>★★★★ ♥</sub></td>
    <td align="center" valign="top"><a href="https://letterboxd.com/myouiyoo/film/project-hail-mary/3/"><img src="https://a.ltrbxd.com/resized/film-poster/6/1/1/2/8/8/611288-project-hail-mary-0-600-0-900-crop.jpg?v=ac31b6ec03" width="110" alt="Project Hail Mary (2026)" title="Project Hail Mary (2026)" /><br/><sub>Project Hail Mary</sub></a><br/><sub>★★★★½ ♥</sub></td>
    <td align="center" valign="top"><a href="https://letterboxd.com/myouiyoo/film/teenage-sex-and-death-at-camp-miasma/1/"><img src="https://a.ltrbxd.com/resized/film-poster/1/1/2/3/8/6/7/1123867-teenage-sex-and-death-at-camp-miasma-0-600-0-900-crop.jpg?v=f6059120f8" width="110" alt="Teenage Sex and Death at Camp Miasma (2026)" title="Teenage Sex and Death at Camp Miasma (2026)" /><br/><sub>Teenage Sex and Death at Camp Miasma</sub></a><br/><sub>★★★½ ♥</sub></td>
    <td align="center" valign="top"><a href="https://letterboxd.com/myouiyoo/film/secretary/"><img src="https://a.ltrbxd.com/resized/sm/upload/14/7l/a1/b6/dZaTYgy6sc6Z8ylaKdXw8yq5sRv-0-600-0-900-crop.jpg?v=59a0235b75" width="110" alt="Secretary (2002)" title="Secretary (2002)" /><br/><sub>Secretary</sub></a><br/><sub>★★★ ♥</sub></td>
    <td align="center" valign="top"><a href="https://letterboxd.com/myouiyoo/film/obsession-2025/"><img src="https://a.ltrbxd.com/resized/film-poster/1/2/3/4/4/7/2/1234472-obsession-2025-2-0-600-0-900-crop.jpg?v=cff6fc00b6" width="110" alt="Obsession (2025)" title="Obsession (2025)" /><br/><sub>Obsession</sub></a><br/><sub>★★★★½ ♥</sub></td>
  </tr>
</table>
<!-- LETTERBOXD:END -->

---

<div align="center">

**Open to technical discussions, collaboration and movie recommendations.** 🍿

<img src="https://komarev.com/ghpvc/?username=jpedro-fsgs&style=flat-square&color=2563EB&label=profile+views" alt="Profile views" />

</div>

<img src="https://capsule-render.vercel.app/api?type=waving&height=110&color=0:2563eb,50:1e3a8a,100:0f172a&section=footer" width="100%" alt="" />
>>>>>>> origin/main
