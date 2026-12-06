import { Component, OnInit } from ‘@angular/core’;
import { RouterLink } from ‘@angular/router’;
import { CommonModule } from ‘@angular/common’;
import { FormsModule } from ‘@angular/forms’;
import { SkinDataService } from ‘../../services/skin-data’;

@Component({
  selector: ‘app-personal-info’,
  imports: [RouterLink, CommonModule, FormsModule],
  templateUrl: ‘./personal-info.html’,
  styleUrl: ‘./personal-info.css’
})
export class PersonalInfoComponent implements OnInit {
  saved = false;
  name = ‘’;
  email = ‘’;

  constructor(private data: SkinDataService) {}

  ngOnInit() {
    const user = this.data.getUser();
    if (user) {
      this.name = user.name || ‘’;
      this.email = user.email || ‘’;
    }
  }

  save() {
    this.data.saveUser(this.name, this.email);
    this.saved = true;
    setTimeout(() => this.saved = false, 2500);
  }
}
