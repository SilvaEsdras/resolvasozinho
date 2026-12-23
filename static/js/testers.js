/**
 * Testadores interativos ao vivo (100% client-side, sem envio de dados externos):
 * - Teclado (acentos, ç, Caps Lock, Num Lock e última tecla pressionada)
 * - Áudio e Microfone (bipe Web Audio API + medidor de volume real do microfone)
 * - Câmera (prévia ao vivo getUserMedia com desligamento automático)
 */
window.SOSTI = window.SOSTI || {};

window.SOSTI.Testers = (() => {
  let audioCtx = null;
  let micStream = null;
  let micRaf = null;
  let camStream = null;

  function stopMic() {
    if (micRaf) {
      cancelAnimationFrame(micRaf);
      micRaf = null;
    }
    if (micStream) {
      micStream.getTracks().forEach((t) => t.stop());
      micStream = null;
    }
  }

  function stopCamera() {
    if (camStream) {
      camStream.getTracks().forEach((t) => t.stop());
      camStream = null;
    }
  }

  function stopAll() {
    stopMic();
    stopCamera();
  }

  function renderTesterHTML(type) {
    if (type === 'keyboard') {
      return `
        <div class="tester-box" data-tester="keyboard">
          <div class="tester-header">
            <strong>⌨️ Testador de Teclado ao Vivo</strong>
            <span class="tester-badge">Teste aqui agora</span>
          </div>
          <p class="tester-desc">Clique na caixa abaixo e digite: <code>ação, coração, 12345</code> para validar acentos, ç e bloco numérico.</p>
          <input type="text" class="tester-input" id="kbTestInput" placeholder="Digite aqui: ação, coração, 12345..." autocomplete="off">
          <div class="kb-indicators">
            <span class="kb-pill" id="kbCaps">Caps Lock: aguardando tecla</span>
            <span class="kb-pill" id="kbNum">Num Lock: aguardando tecla</span>
            <span class="kb-pill" id="kbLast">Última tecla: -</span>
          </div>
        </div>
      `;
    }

    if (type === 'audio') {
      return `
        <div class="tester-box" data-tester="audio">
          <div class="tester-header">
            <strong>🎧 Testador de Som e Microfone</strong>
            <span class="tester-badge">Sem sair da página</span>
          </div>
          <p class="tester-desc">Teste primeiro se sai som no fone/caixa e depois valide se o microfone capta sua voz.</p>
          <div class="tester-actions">
            <button type="button" class="btn btn-secondary btn-sm" id="btnTestSpeaker">🔊 Tocar Som de Teste</button>
            <button type="button" class="btn btn-secondary btn-sm" id="btnTestMic">🎙️ Testar Microfone</button>
            <button type="button" class="btn btn-outline btn-sm hidden" id="btnStopMic">⏹️ Parar Microfone</button>
          </div>
          <div class="mic-meter-wrap hidden" id="micMeterWrap">
            <div class="mic-meter-track">
              <div class="mic-meter-fill" id="micMeterFill"></div>
            </div>
            <span class="mic-status" id="micStatus">Fale algo perto do microfone...</span>
          </div>
        </div>
      `;
    }

    if (type === 'camera') {
      return `
        <div class="tester-box" data-tester="camera">
          <div class="tester-header">
            <strong>📷 Testador de Câmera ao Vivo</strong>
            <span class="tester-badge">Privado no navegador</span>
          </div>
          <p class="tester-desc">A imagem aparece apenas na sua tela para confirmar que a webcam não está bloqueada nem tampada.</p>
          <div class="tester-actions">
            <button type="button" class="btn btn-secondary btn-sm" id="btnTestCam">📷 Ligar Prévia da Câmera</button>
            <button type="button" class="btn btn-outline btn-sm hidden" id="btnStopCam">⏹️ Desligar Câmera</button>
          </div>
          <div class="cam-preview-wrap hidden" id="camPreviewWrap">
            <video id="camVideo" autoplay playsinline muted></video>
          </div>
          <p class="tester-feedback hidden" id="camFeedback"></p>
        </div>
      `;
    }

    return '';
  }

  function bindEvents(container) {
    stopAll();

    const kbInput = container.querySelector('#kbTestInput');
    if (kbInput) {
      const capsEl = container.querySelector('#kbCaps');
      const numEl = container.querySelector('#kbNum');
      const lastEl = container.querySelector('#kbLast');

      const updateFlags = (e) => {
        const caps = e.getModifierState && e.getModifierState('CapsLock');
        const num = e.getModifierState && e.getModifierState('NumLock');
        capsEl.textContent = `Caps Lock: ${caps ? 'LIGADO' : 'desligado'}`;
        capsEl.classList.toggle('kb-pill-warn', !!caps);
        numEl.textContent = `Num Lock: ${num ? 'LIGADO' : 'desligado'}`;
        numEl.classList.toggle('kb-pill-ok', !!num);
        lastEl.textContent = `Última tecla: ${e.key === ' ' ? 'Espaço' : e.key}`;
      };

      kbInput.addEventListener('keydown', updateFlags);
      kbInput.addEventListener('keyup', updateFlags);
    }

    const btnSpeaker = container.querySelector('#btnTestSpeaker');
    if (btnSpeaker) {
      btnSpeaker.addEventListener('click', () => {
        try {
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          audioCtx = audioCtx || new AudioCtx();
          if (audioCtx.state === 'suspended') audioCtx.resume();
          const now = audioCtx.currentTime;
          [440, 554.37, 659.25].forEach((freq, idx) => {
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, now + idx * 0.16);
            gain.gain.setValueAtTime(0.001, now + idx * 0.16);
            gain.gain.exponentialRampToValueAtTime(0.18, now + idx * 0.16 + 0.03);
            gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.16 + 0.15);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start(now + idx * 0.16);
            osc.stop(now + idx * 0.16 + 0.16);
          });
        } catch {
          alert('Não foi possível reproduzir o som neste navegador. Verifique o volume do Windows.');
        }
      });
    }

    const btnMic = container.querySelector('#btnTestMic');
    const btnStopMic = container.querySelector('#btnStopMic');
    const micWrap = container.querySelector('#micMeterWrap');
    const micFill = container.querySelector('#micMeterFill');
    const micStatus = container.querySelector('#micStatus');

    if (btnMic && btnStopMic) {
      btnMic.addEventListener('click', async () => {
        stopMic();
        micWrap.classList.remove('hidden');
        micStatus.textContent = 'Solicitando permissão do microfone...';
        try {
          micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          const ctx = new AudioCtx();
          const src = ctx.createMediaStreamSource(micStream);
          const analyser = ctx.createAnalyser();
          analyser.fftSize = 256;
          src.connect(analyser);
          const data = new Uint8Array(analyser.frequencyBinCount);

          btnMic.classList.add('hidden');
          btnStopMic.classList.remove('hidden');
          micStatus.textContent = 'Microfone ativo! Fale algo e observe a barra verde se mover.';

          const loop = () => {
            analyser.getByteFrequencyData(data);
            let sum = 0;
            for (let i = 0; i < data.length; i++) sum += data[i];
            const avg = sum / data.length;
            const pct = Math.min(100, Math.round((avg / 90) * 100));
            micFill.style.width = `${pct}%`;
            micRaf = requestAnimationFrame(loop);
          };
          loop();
        } catch {
          micFill.style.width = '0%';
          micStatus.textContent = 'Não foi possível acessar o microfone. Clique no cadeado ao lado do endereço do site e libere a permissão.';
        }
      });

      btnStopMic.addEventListener('click', () => {
        stopMic();
        micFill.style.width = '0%';
        micStatus.textContent = 'Teste de microfone encerrado.';
        btnStopMic.classList.add('hidden');
        btnMic.classList.remove('hidden');
      });
    }

    const btnCam = container.querySelector('#btnTestCam');
    const btnStopCam = container.querySelector('#btnStopCam');
    const camWrap = container.querySelector('#camPreviewWrap');
    const camVideo = container.querySelector('#camVideo');
    const camFeedback = container.querySelector('#camFeedback');

    if (btnCam && btnStopCam) {
      btnCam.addEventListener('click', async () => {
        stopCamera();
        camFeedback.classList.remove('hidden');
        camFeedback.textContent = 'Solicitando acesso à câmera...';
        try {
          camStream = await navigator.mediaDevices.getUserMedia({ video: true });
          camVideo.srcObject = camStream;
          camWrap.classList.remove('hidden');
          btnCam.classList.add('hidden');
          btnStopCam.classList.remove('hidden');
          camFeedback.textContent = 'Câmera funcionando! Se a imagem estiver toda preta, verifique a trava física na lente do notebook.';
        } catch {
          camWrap.classList.add('hidden');
          camFeedback.textContent = 'Câmera bloqueada ou em uso por outro app (Teams/Zoom). Feche outros programas ou libere no cadeado do navegador.';
        }
      });

      btnStopCam.addEventListener('click', () => {
        stopCamera();
        camVideo.srcObject = null;
        camWrap.classList.add('hidden');
        btnStopCam.classList.add('hidden');
        btnCam.classList.remove('hidden');
        camFeedback.textContent = 'Câmera desligada.';
      });
    }
  }

  return { renderTesterHTML, bindEvents, stopAll };
})();
