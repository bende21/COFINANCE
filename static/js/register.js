function goStep(step) {
  if (step === 2 && !validateStep1()) return;
  if (step === 3 && !validateStep2()) return;
  if (step === 3) fillSummary();

  document.querySelectorAll('.form-section').forEach(s => s.classList.remove('active'));
  document.getElementById(`section-${step}`).classList.add('active');

  for (let i = 1; i <= 3; i++) {
    const ind = document.getElementById(`step-ind-${i}`);
    ind.classList.remove('active', 'done');
    if (i < step)  ind.classList.add('done');
    if (i === step) ind.classList.add('active');
    if (i < step) ind.querySelector('.step-circle').innerHTML = '<i class="bi bi-check"></i>';
    else ind.querySelector('.step-circle').textContent = i;
  }
}

function validateStep1() {
  const pwd1 = document.getElementById('password1').value;
  const pwd2 = document.getElementById('password2').value;
  const err  = document.getElementById('err-password');

  if (pwd1.length < 8) {
    err.textContent = 'Le mot de passe doit contenir au moins 8 caractères.';
    return false;
  }
  if (pwd1 !== pwd2) {
    err.textContent = 'Les mots de passe ne correspondent pas.';
    return false;
  }
  err.textContent = '';
  return true;
}

function validateStep2() {
  const email = document.querySelector('[name=email]').value;
  const tel   = document.querySelector('[name=telephone]').value;
  if (!email || !tel) {
    alert('Veuillez remplir tous les champs obligatoires.');
    return false;
  }
  return true;
}

function fillSummary() {
  const get = name => document.querySelector(`[name=${name}]`)?.value || '—';
  document.getElementById('sum-nom').textContent      = `${get('first_name')} ${get('last_name')}`;
  document.getElementById('sum-username').textContent = get('username');
  document.getElementById('sum-email').textContent    = get('email');
  document.getElementById('sum-tel').textContent      = get('telephone');
  document.getElementById('sum-region').textContent   = get('region') || 'Non précisée';
}

function togglePwd(inputId, iconId) {
  const input = document.getElementById(inputId);
  const icon  = document.getElementById(iconId);
  if (input.type === 'password') {
    input.type = 'text';
    icon.className = 'bi bi-eye-slash';
  } else {
    input.type = 'password';
    icon.className = 'bi bi-eye';
  }
}
