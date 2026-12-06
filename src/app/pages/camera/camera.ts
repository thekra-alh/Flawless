import { Component, ElementRef, ViewChild, OnDestroy } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';
import { SkinDataService } from '../../services/skin-data';

const AI_API = 'https://flawless-sm40.onrender.com';

@Component({
  selector: 'app-camera',
  imports: [RouterLink, CommonModule],
  templateUrl: './camera.html',
  styleUrl: './camera.css'
})
export class CameraComponent implements OnDestroy {
  @ViewChild('video') video!: ElementRef<HTMLVideoElement>;
  streaming = false;
  analyzing = false;
  error = '';
  private stream: MediaStream | null = null;

  constructor(private data: SkinDataService, private router: Router) {}

  async start() {
    this.error = '';
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } });
      this.streaming = true;
      setTimeout(() => {
        this.video.nativeElement.srcObject = this.stream;
        this.video.nativeElement.play();
      });
    } catch {
      this.error = 'Camera access denied. Please allow permission and try again.';
    }
  }

  async capture() {
    const v = this.video.nativeElement;
    const canvas = document.createElement('canvas');
    canvas.width = v.videoWidth; canvas.height = v.videoHeight;
    canvas.getContext('2d')!.drawImage(v, 0, 0);
    const dataUrl = canvas.toDataURL('image/jpeg');
    this.data.savePhoto(dataUrl);
    this.stop();
    this.analyzing = true; this.error = '';
    try {
      const res = await fetch(dataUrl);
      const blob = await res.blob();
      const form = new FormData();
      form.append('image', blob, 'photo.jpg');
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 120000);
      try {
        const aiRes = await fetch(`${AI_API}/predict`, { method: 'POST', body: form, signal: controller.signal });
        clearTimeout(timer);
        if (aiRes.ok) { const result = await aiRes.json(); this.data.saveAiResult(result); }
        else { this.data.saveAiResult(null); }
      } catch { clearTimeout(timer); this.data.saveAiResult(null); }
    } catch { this.data.saveAiResult(null); }
    this.data.saveScan();
    this.analyzing = false;
    this.router.navigate(['/results']);
  }

  async onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (!input.files?.length) return;
    const file = input.files[0];
    const reader = new FileReader();
    reader.onload = async () => {
      const dataUrl = reader.result as string;
      this.data.savePhoto(dataUrl);
      this.analyzing = true; this.error = '';
      try {
        const form = new FormData();
        form.append('image', file, file.name);
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 120000);
        try {
          const aiRes = await fetch(`${AI_API}/predict`, { method: 'POST', body: form, signal: controller.signal });
          clearTimeout(timer);
          if (aiRes.ok) { const result = await aiRes.json(); this.data.saveAiResult(result); }
          else { this.data.saveAiResult(null); }
        } catch { clearTimeout(timer); this.data.saveAiResult(null); }
      } catch { this.data.saveAiResult(null); }
      this.data.saveScan();
      this.analyzing = false;
      this.router.navigate(['/results']);
    };
    reader.readAsDataURL(file);
  }

  stop() { this.stream?.getTracks().forEach(t => t.stop()); this.stream = null; this.streaming = false; }
  ngOnDestroy() { this.stop(); }
}
