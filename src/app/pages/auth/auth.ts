import { Component } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SkinDataService } from '../../services/skin-data';

@Component({
  selector: 'app-auth',
  imports: [RouterLink, CommonModule, FormsModule],
  templateUrl: './auth.html',
  styleUrl: './auth.css'
})
export class AuthComponent {

  constructor(private data: SkinDataService, private router: Router) {}

  isLogin = true;

  name = '';
  email = '';
  password = '';
  errorMessage = '';
  isLoading = false;

  async submit() {
    this.errorMessage = '';
    this.isLoading = true;

    const API = 'https://flawless-backend-1.onrender.com/api/auth';

    try {
      if (this.isLogin) {
        const res = await fetch(`${API}/login`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: this.email, password: this.password })
        });

        const data = await res.json();

        if (data.success) {
          localStorage.setItem('flawless_token', data.token);
          this.data.saveUser(data.user.name, data.user.email);
          this.router.navigate(['/survey']);
        } else {
          this.errorMessage = data.message || 'Invalid email or password';
        }

      } else {
        const res = await fetch(`${API}/register`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: this.name, email: this.email, password: this.password })
        });

        const data = await res.json();

        if (data.success) {
          this.data.saveUser(data.user.name, data.user.email);
          this.isLogin = true;
          this.errorMessage = '';
          alert('Registered successfully! Please login');
        } else {
          this.errorMessage = data.message || 'Registration failed';
        }
      }
    } catch (err) {
      this.errorMessage = 'Server connection error';
    } finally {
      this.isLoading = false;
    }
  }
}
