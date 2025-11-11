/**
 * Internationalization (i18n) Configuration
 * Supports multiple languages for global reach
 */

import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Translation resources
const resources = {
  en: {
    translation: {
      // Navigation
      nav: {
        tools: 'Tools',
        pricing: 'Pricing',
        dashboard: 'Dashboard',
        history: 'History',
        settings: 'Settings',
        login: 'Login',
        signup: 'Sign Up',
        logout: 'Logout',
      },
      // Home page
      home: {
        title: 'Fast, Secure PDF Tools',
        subtitle: 'Convert, merge, compress, and edit PDF files online for free',
        cta_pro: 'Get PRO - $9.99/mo',
        cta_browse: 'Browse Tools',
        why_choose: 'Why Choose Us?',
        feature_fast: 'Lightning Fast',
        feature_fast_desc: '5x faster processing with PRO subscription',
        feature_secure: 'Secure & Private',
        feature_secure_desc: 'Files automatically deleted after 1 hour',
        feature_quality: 'High Quality',
        feature_quality_desc: '95%+ conversion accuracy guaranteed',
      },
      // Tools
      tools: {
        pdf_to_word: 'PDF to Word',
        merge_pdf: 'Merge PDF',
        compress_pdf: 'Compress PDF',
        pdf_to_jpg: 'PDF to JPG',
        split_pdf: 'Split PDF',
        word_to_pdf: 'Word to PDF',
        excel_to_pdf: 'Excel to PDF',
        ppt_to_pdf: 'PowerPoint to PDF',
        jpg_to_pdf: 'JPG to PDF',
        rotate_pdf: 'Rotate PDF',
        protect_pdf: 'Protect PDF',
        unlock_pdf: 'Unlock PDF',
      },
      // Pricing
      pricing: {
        free_plan: 'Free Plan',
        pro_plan: 'PRO Plan',
        per_month: '/month',
        start_trial: 'Start 7-Day Free Trial',
        subscribe: 'Subscribe Now',
        unlimited: 'Unlimited',
        conversions: 'conversions',
        per_day: 'per day',
        max_file_size: 'max file size',
        processing_speed: 'processing speed',
        ads: 'Advertisements',
        batch_processing: 'Batch processing',
        priority_support: 'Priority support',
        api_access: 'API access',
      },
      // Common
      common: {
        upload: 'Upload',
        download: 'Download',
        convert: 'Convert',
        processing: 'Processing',
        completed: 'Completed',
        failed: 'Failed',
        cancel: 'Cancel',
        save: 'Save',
        delete: 'Delete',
        edit: 'Edit',
        back: 'Back',
        next: 'Next',
        finish: 'Finish',
        loading: 'Loading...',
        error: 'Error',
        success: 'Success',
      },
    },
  },
  es: {
    translation: {
      nav: {
        tools: 'Herramientas',
        pricing: 'Precios',
        dashboard: 'Panel',
        history: 'Historial',
        settings: 'Configuración',
        login: 'Iniciar sesión',
        signup: 'Registrarse',
        logout: 'Cerrar sesión',
      },
      home: {
        title: 'Herramientas PDF Rápidas y Seguras',
        subtitle: 'Convierte, fusiona, comprime y edita archivos PDF en línea gratis',
        cta_pro: 'Obtener PRO - $9.99/mes',
        cta_browse: 'Explorar Herramientas',
        why_choose: '¿Por Qué Elegirnos?',
        feature_fast: 'Súper Rápido',
        feature_fast_desc: '5x más rápido con suscripción PRO',
        feature_secure: 'Seguro y Privado',
        feature_secure_desc: 'Archivos eliminados automáticamente después de 1 hora',
        feature_quality: 'Alta Calidad',
        feature_quality_desc: '95%+ precisión de conversión garantizada',
      },
      tools: {
        pdf_to_word: 'PDF a Word',
        merge_pdf: 'Fusionar PDF',
        compress_pdf: 'Comprimir PDF',
        pdf_to_jpg: 'PDF a JPG',
        split_pdf: 'Dividir PDF',
        word_to_pdf: 'Word a PDF',
        excel_to_pdf: 'Excel a PDF',
        ppt_to_pdf: 'PowerPoint a PDF',
        jpg_to_pdf: 'JPG a PDF',
        rotate_pdf: 'Rotar PDF',
        protect_pdf: 'Proteger PDF',
        unlock_pdf: 'Desbloquear PDF',
      },
      pricing: {
        free_plan: 'Plan Gratuito',
        pro_plan: 'Plan PRO',
        per_month: '/mes',
        start_trial: 'Iniciar Prueba Gratuita de 7 Días',
        subscribe: 'Suscribirse Ahora',
        unlimited: 'Ilimitado',
        conversions: 'conversiones',
        per_day: 'por día',
        max_file_size: 'tamaño máximo de archivo',
        processing_speed: 'velocidad de procesamiento',
        ads: 'Anuncios',
        batch_processing: 'Procesamiento por lotes',
        priority_support: 'Soporte prioritario',
        api_access: 'Acceso API',
      },
      common: {
        upload: 'Subir',
        download: 'Descargar',
        convert: 'Convertir',
        processing: 'Procesando',
        completed: 'Completado',
        failed: 'Fallido',
        cancel: 'Cancelar',
        save: 'Guardar',
        delete: 'Eliminar',
        edit: 'Editar',
        back: 'Atrás',
        next: 'Siguiente',
        finish: 'Finalizar',
        loading: 'Cargando...',
        error: 'Error',
        success: 'Éxito',
      },
    },
  },
  fr: {
    translation: {
      nav: {
        tools: 'Outils',
        pricing: 'Tarifs',
        dashboard: 'Tableau de bord',
        history: 'Historique',
        settings: 'Paramètres',
        login: 'Connexion',
        signup: 'S\'inscrire',
        logout: 'Déconnexion',
      },
      home: {
        title: 'Outils PDF Rapides et Sécurisés',
        subtitle: 'Convertissez, fusionnez, compressez et modifiez des fichiers PDF en ligne gratuitement',
        cta_pro: 'Obtenir PRO - $9.99/mois',
        cta_browse: 'Parcourir les outils',
        why_choose: 'Pourquoi Nous Choisir?',
        feature_fast: 'Ultra Rapide',
        feature_fast_desc: '5x plus rapide avec abonnement PRO',
        feature_secure: 'Sécurisé et Privé',
        feature_secure_desc: 'Fichiers supprimés automatiquement après 1 heure',
        feature_quality: 'Haute Qualité',
        feature_quality_desc: '95%+ précision de conversion garantie',
      },
    },
  },
  de: {
    translation: {
      nav: {
        tools: 'Werkzeuge',
        pricing: 'Preise',
        dashboard: 'Dashboard',
        history: 'Verlauf',
        settings: 'Einstellungen',
        login: 'Anmelden',
        signup: 'Registrieren',
        logout: 'Abmelden',
      },
      home: {
        title: 'Schnelle, Sichere PDF-Tools',
        subtitle: 'PDF-Dateien kostenlos online konvertieren, zusammenführen, komprimieren und bearbeiten',
        cta_pro: 'PRO holen - $9.99/Monat',
        cta_browse: 'Tools durchsuchen',
        why_choose: 'Warum uns wählen?',
        feature_fast: 'Blitzschnell',
        feature_fast_desc: '5x schnellere Verarbeitung mit PRO-Abonnement',
        feature_secure: 'Sicher & Privat',
        feature_secure_desc: 'Dateien werden nach 1 Stunde automatisch gelöscht',
        feature_quality: 'Hohe Qualität',
        feature_quality_desc: '95%+ Konvertierungsgenauigkeit garantiert',
      },
    },
  },
};

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'en', // Default language
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false,
    },
  });

export default i18n;
