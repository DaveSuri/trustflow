import api from './api';
import type { User } from '../types';

export interface OTPLoginRequest {
  access_token: string; // JWT token from MSG91 widget
}

export interface OTPRegisterRequest {
  access_token: string; // JWT token from MSG91 widget
  email?: string;
  full_name?: string;
  role: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export const authService = {
  async login(otpToken: string): Promise<LoginResponse> {
    const response = await api.post('/auth/login', { access_token: otpToken });
    const { access_token, token_type, user } = response.data;
    localStorage.setItem('access_token', access_token);
    return { access_token, token_type, user };
  },

  async register(data: OTPRegisterRequest): Promise<LoginResponse> {
    const response = await api.post('/auth/register', data);
    const { access_token, token_type, user } = response.data;
    localStorage.setItem('access_token', access_token);
    return { access_token, token_type, user };
  },

  async logout(): Promise<void> {
    localStorage.removeItem('access_token');
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get('/auth/me');
    return response.data;
  },

  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  },
};
