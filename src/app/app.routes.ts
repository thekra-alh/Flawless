import { Routes } from '@angular/router';
import { LandingComponent } from './pages/landing/landing';
import { AuthComponent } from './pages/auth/auth';
import { SurveyComponent } from './pages/survey/survey';
import { CameraComponent } from './pages/camera/camera';
import { ResultsComponent } from './pages/results/results';
import { HistoryComponent } from './pages/history/history';
import { ProfileComponent } from './pages/profile/profile';

export const routes: Routes = [
  { path: '', component: LandingComponent },
  { path: 'auth', component: AuthComponent },
  { path: 'survey', component: SurveyComponent },
  { path: 'camera', component: CameraComponent },
  { path: 'results', component: ResultsComponent },
  { path: 'history', component: HistoryComponent },
  { path: 'profile', component: ProfileComponent },
  { path: '**', redirectTo: '' }
];
