/**
 * FINAI - Document Upload & Registration JavaScript
 * Handles file uploads, form validation, and API communication
 */

const API_BASE = window.location.origin;  // Same origin

// State management
const formState = {
    step: 1,
    personalInfo: {},
    documents: {
        cni_recto: null,
        cni_verso: null,
        selfie: null,
        income_proof: null,
        other: []
    }
};

// Allowed file types
const ALLOWED_EXTENSIONS = {
    'image': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
    'document': ['pdf']
};

const MAX_FILE_SIZE_MB = 10;

// ==========================================
// STEP NAVIGATION
// ==========================================

function nextStep(step) {
    // Validate current step
    if (!validateStep(formState.step)) {
        showToast('Veuillez remplir tous les champs obligatoires', 'error');
        return;
    }

    formState.step = step;
    updateUI();
}

function prevStep(step) {
    formState.step = step;
    updateUI();
}

function updateUI() {
    // Update form containers
    document.querySelectorAll('.form-container').forEach(el => {
        el.classList.remove('active');
    });
    document.getElementById(`step${formState.step}`).classList.add('active');

    // Update progress bar
    document.querySelectorAll('.progress-step').forEach((el, index) => {
        el.classList.remove('active', 'completed');
        if (index + 1 < formState.step) {
            el.classList.add('completed');
        } else if (index + 1 === formState.step) {
            el.classList.add('active');
        }
    });

    // Enable/disable next button on step 2 based on CNI upload
    if (formState.step === 2) {
        const hasRecto = !!formState.documents.cni_recto;
        const hasVerso = !!formState.documents.cni_verso;
        document.getElementById('step2_next').disabled = !(hasRecto && hasVerso);
    }
}

// ==========================================
// FILE HANDLING
// ==========================================

function handleFileSelect(event, docType) {
    const file = event.target.files[0];
    if (!file) return;

    // Validate file
    const validation = validateFile(file);
    if (!validation.valid) {
        showToast(validation.message, 'error');
        return;
    }

    // Read and preview
    const reader = new FileReader();
    reader.onload = function(e) {
        const preview = document.getElementById(`preview_${docType}`);
        preview.innerHTML = '';

        if (file.type.startsWith('image/')) {
            const img = document.createElement('img');
            img.src = e.target.result;
            preview.appendChild(img);
        } else if (file.type === 'application/pdf') {
            preview.innerHTML = `
                <div class="pdf-preview">
                    <i class="fas fa-file-pdf"></i>
                    <p>${file.name}</p>
                </div>
            `;
        }

        // Show filename
        const fileName = document.createElement('div');
        fileName.className = 'file-name';
        fileName.textContent = file.name;
        preview.appendChild(fileName);

        // Mark upload area as having file
        document.getElementById(`${docType}_area`).classList.add('has-file');

        // Store file
        formState.documents[docType] = file;

        // Update status
        const status = document.getElementById(`status_${docType}`);
        status.textContent = '✓ Fichier prêt';
        status.className = 'file-status success';

        console.log(`File uploaded: ${docType}`, file.name, file.size);
    };

    reader.readAsDataURL(file);
}

function validateFile(file) {
    // Size check
    if (file.size > MAX_FILE_SIZE_MB * 1024 * 1024) {
        return { valid: false, message: `Fichier trop volumineux (max ${MAX_FILE_SIZE_MB}MB)` };
    }

    // Extension check
    const ext = file.name.split('.').pop().toLowerCase();
    const isImage = ALLOWED_EXTENSIONS.image.includes(ext);
    const isDoc = ALLOWED_EXTENSIONS.document.includes(ext);

    if (!isImage && !isDoc) {
        return { valid: false, message: 'Type de fichier non autorisé' };
    }

    return { valid: true };
}

// ==========================================
// FORM DATA COLLECTION
// ==========================================

function collectPersonalInfo() {
    const info = {};
    const fields = ['nom', 'prenom', 'date_naissance', 'cni_number', 'telephone', 'email', 'adresse', 'profession', 'revenu'];

    fields.forEach(field => {
        const el = document.getElementById(field);
        info[field] = el.value.trim();
    });

    return info;
}

// ==========================================
// API COMMUNICATION
// ==========================================

async function submitAll() {
    // Validate all steps
    if (!validateStep(1) || !validateStep(2)) {
        showToast('Veuillez compléter toutes les étapes', 'error');
        return;
    }

    // Show loading
    showLoading(true);

    try {
        // 1. Collect personal info
        formState.personalInfo = collectPersonalInfo();

        // 2. Create FormData for files
        const formData = new FormData();
        formData.append('personal_info', JSON.stringify(formState.personalInfo));

        // Append files
        Object.keys(formState.documents).forEach(key => {
            const file = formState.documents[key];
            if (file) {
                formData.append(key, file);
            }
        });

        // 3. Send to backend
        const token = generateDemoToken();  // For demo only

        const response = await axios.post(`${API_BASE}/api/upload`, formData, {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'multipart/form-data'
            },
            maxContentLength: Infinity,
            maxBodyLength: Infinity
        });

        if (response.data.success) {
            // Success! Move to step 4
            formState.step = 4;
            updateUI();
            showToast('Dossier soumis avec succès !', 'success');
        } else {
            showToast(response.data.message || 'Erreur lors de l\'envoi', 'error');
        }

    } catch (error) {
        console.error('Submission error:', error);
        const msg = error.response?.data?.detail || 'Erreur de connexion au serveur';
        showToast(msg, 'error');
    } finally {
        showLoading(false);
    }
}

// ==========================================
// VALIDATION
// ==========================================

function validateStep(step) {
    if (step === 1) {
        const required = ['nom', 'prenom', 'date_naissance', 'cni_number', 'telephone', 'adresse', 'profession', 'revenu'];
        for (let field of required) {
            const el = document.getElementById(field);
            if (!el.value.trim()) {
                el.focus();
                return false;
            }
        }
        // Validate phone format (basic)
        const phone = document.getElementById('telephone').value;
        if (!/^[\d\s]{10,}$/.test(phone.replace(/\D/g, ''))) {
            showToast('Numéro de téléphone invalide', 'error');
            return false;
        }
    }

    if (step === 2) {
        if (!formState.documents.cni_recto) {
            showToast('Veuillez télécharger le recto de la CNI', 'error');
            return false;
        }
        if (!formState.documents.cni_verso) {
            showToast('Veuillez télécharger le verso de la CNI', 'error');
            return false;
        }
    }

    return true;
}

// ==========================================
// UTILITIES
// ==========================================

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toast_message');

    toast.className = 'toast';
    toast.classList.add(type);
    toastMsg.textContent = message;

    setTimeout(() => toast.classList.add('show'), 10);

    setTimeout(() => {
        toast.classList.remove('show');
    }, 4000);
}

function showLoading(show) {
    const overlay = document.getElementById('loading_overlay');
    if (show) {
        overlay.classList.add('show');
    } else {
        overlay.classList.remove('show');
    }
}

function generateDemoToken() {
    // For demo purposes - generates a JWT without password
    // In production, this would be replaced by proper login
    const payload = {
        sub: "demo_user_" + Date.now(),
        is_admin: false,
        type: "demo"
    };

    // Simple base64 encode (NOT SECURE - for demo only)
    return btoa(JSON.stringify(payload));
}

// ==========================================
// INITIALIZATION
// ==========================================

document.addEventListener('DOMContentLoaded', function() {
    // File input listeners for change event
    ['cni_recto', 'cni_verso', 'selfie', 'income_proof', 'other_docs'].forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('change', (e) => handleFileSelect(e, id.replace('_area', '').replace('_', '_')));
        }
    });

    console.log('FINAI Registration Form initialized');
});
