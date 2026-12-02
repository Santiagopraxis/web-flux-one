function openModal() {
  const modal = document.getElementById('demo-modal');
  if (modal) {
    modal.classList.add('active');
    document.body.style.overflow = 'hidden'; // Prevent scrolling
  }
}

function closeModal() {
  const modal = document.getElementById('demo-modal');
  if (modal) {
    modal.classList.remove('active');
    document.body.style.overflow = ''; // Restore scrolling
  }
}

function submitDemoForm(event) {
  event.preventDefault();
  
  const formData = new FormData(event.target);
  const data = Object.fromEntries(formData);
  
  // Simulation of backend submission
  console.log('Demo form submitted:', data);
  
  const submitBtn = event.target.querySelector('button[type="submit"]');
  const originalText = submitBtn.textContent;
  submitBtn.textContent = 'Enviando...';
  submitBtn.disabled = true;

  setTimeout(() => {
    alert('¡Gracias! Nos pondremos en contacto en menos de 24 horas.');
    closeModal();
    event.target.reset();
    submitBtn.textContent = originalText;
    submitBtn.disabled = false;
  }, 1000);
}

// Close modal on Escape key
document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape') {
    closeModal();
  }
});


// Dynamic language and country options for "Que necesitas" select in modal
document.addEventListener('DOMContentLoaded', function() {
  const modalForm = document.getElementById('modal-demo-form');
  if (modalForm) {
    const paisSelect = modalForm.querySelector('select[name="pais"]');
    const necesidadSelect = modalForm.querySelector('select[name="necesidad"]');
    
    if (paisSelect && necesidadSelect) {
      function updateNecesidadOptions() {
        const country = paisSelect.value;
        const isEnglish = document.documentElement.lang === 'en';
        
        // Find the collection option (it could have value 'recaudo' or 'cobranza')
        let collectionOption = Array.from(necesidadSelect.options).find(opt => opt.value === 'recaudo' || opt.value === 'cobranza');
        
        if (collectionOption) {
          if (country === 'MX') {
            collectionOption.value = 'cobranza';
            collectionOption.textContent = isEnglish ? 'Collection' : 'Cobranza';
          } else {
            // Default to CO / recaudo
            collectionOption.value = 'recaudo';
            collectionOption.textContent = isEnglish ? 'Collection' : 'Recaudo';
          }
        }
      }
      
      paisSelect.addEventListener('change', updateNecesidadOptions);
      // Run once on load to sync initial state
      updateNecesidadOptions();
    }
  }
});


// ---------------------------------------------------------------------------
// Formulario de demo de Automata (/f/praxis) embebido en el pop-up "Comienza hoy".
// Reemplaza el formulario simulado de cada página por el real, que guarda el lead
// en Automata.
// ---------------------------------------------------------------------------
(function () {
  var FORM_URL = 'https://salexone.cloud/f/praxis?insertado=1';

  function formUrl() {
    var url = new URL(FORM_URL);
    url.searchParams.set('insertado', '1');
    var page = new URLSearchParams(location.search);
    page.forEach(function (value, key) {
      if (key.indexOf('utm_') === 0) url.searchParams.set(key, value);
    });
    if (!page.get('utm_source')) url.searchParams.set('utm_source', 'web');
    return url.toString();
  }

  function mount() {
    var container = document.querySelector('#demo-modal .modal-container');
    if (!container || container.classList.contains('is-automata')) return;
    var close = container.querySelector('.modal-close');
    container.innerHTML = '';
    if (close) container.appendChild(close);
    var iframe = document.createElement('iframe');
    iframe.className = 'automata-form';
    iframe.title = document.documentElement.lang === 'en' ? 'Book your fluX demo' : 'Agenda tu demo de fluX';
    iframe.loading = 'lazy';
    iframe.src = formUrl();
    container.appendChild(iframe);
    var p = (window.location.pathname || '').toLowerCase();
    if (p.indexOf('/mx') !== -1) {
      var note = document.createElement('div');
      note.className = 'automata-legal-note';
      note.style.cssText = 'padding:8px 16px;font-size:11px;line-height:1.4;color:#64748b;background:#f8fafc;border-top:1px solid rgba(15,23,42,0.06);text-align:center;';
      var avisoUrl = (p.indexOf('/en/') !== -1 ? '../../' : '../') + 'legal/mx-aviso-privacidad';
      note.innerHTML = document.documentElement.lang === 'en'
        ? 'Submitting requests information or a demonstration. It does not contract services, authorize charges or consent to a referral to GETNET. Operated in Mexico by Trueque Digital, S.A. de C.V. See the <a href="' + avisoUrl + '" target="_blank" rel="noopener" style="color:#0f172a;text-decoration:underline;">Privacy Notice</a>.'
        : 'El envío solicita información o una demostración. No contrata servicios, no autoriza cargos ni consiente una referencia a GETNET. Operado en México por Trueque Digital, S.A. de C.V. Consulte el <a href="' + avisoUrl + '" target="_blank" rel="noopener" style="color:#0f172a;text-decoration:underline;">Aviso de Privacidad Integral</a>.';
      container.appendChild(note);
    }
    container.classList.add('is-automata');
  }

  // El formulario avisa su alto para que el pop-up no tenga doble barra de desplazamiento.
  window.addEventListener('message', function (event) {
    var data = event.data;
    if (!data || data.type !== 'automata-form-height') return;
    var iframe = document.querySelector('#demo-modal iframe.automata-form');
    if (iframe && event.source === iframe.contentWindow) {
      iframe.style.height = Math.max(420, Number(data.height) || 0) + 'px';
    }
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
})();
