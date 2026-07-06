import { initializeApp } from "https://www.gstatic.com/firebasejs/9.22.0/firebase-app.js";
import { getAuth } from "https://www.gstatic.com/firebasejs/9.22.0/firebase-auth.js";

// Firebase Configuration
const firebaseConfig = {
  apiKey: "AIzaSyCsloM4Rku0_P0OsOfQbP_PmhBnuYPFJhU",
  authDomain: "aroghiyaullagam-e78eb.firebaseapp.com",
  databaseURL: "https://aroghiyaullagam-e78eb-default-rtdb.firebaseio.com",
  projectId: "aroghiyaullagam-e78eb",
  storageBucket: "aroghiyaullagam-e78eb.firebasestorage.app",
  messagingSenderId: "336374595221",
  appId: "1:336374595221:web:dd1ca052b1f3702071659c"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const auth = getAuth(app);

export { app, auth };
