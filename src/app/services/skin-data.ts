{ title: 'Salicylic Acid', text: 'Use a 2% BHA cleanser to keep pores clear.' },
        { title: 'Daily SPF 50+', text: 'Protect every morning, rain or shine.' }
      ];
      if (lvl === 2) return [
        { title: 'Niacinamide Serum', text: 'Apply 5-10% daily to reduce inflammation.' },
        { title: 'Benzoyl Peroxide', text: 'Use spot treatment at night on active breakouts.' }
      ];
      return [
        { title: 'Consult a Dermatologist', text: 'Severe acne benefits from professional treatment.' },
        { title: 'Avoid Touching Face', text: 'Reduces bacteria spread and inflammation.' }
      ];
    }
    const i = this.answers[2];
    if (i === 0) return [
      { title: 'Niacinamide Serum', text: 'Apply 5-10% daily to regulate sebum.' },
      { title: 'Daily SPF 50+', text: 'Protect every morning, rain or shine.' }
    ];
    if (i === 1) return [
      { title: 'Vitamin C Serum', text: 'Use each morning to brighten uneven tone.' },
      { title: 'Daily SPF 50+', text: 'Essential to prevent new dark spots.' }
    ];
    if (i === 2) return [
      { title: 'Retinol', text: 'Start 2 nights a week and build up slowly.' },
      { title: 'Daily SPF 50+', text: 'The most effective anti-aging step.' }
    ];
    return [
      { title: 'Hyaluronic Acid', text: 'Apply on damp skin, then seal with moisturizer.' },
      { title: 'Ceramide Cream', text: 'Use nightly to restore the skin barrier.' }
    ];
  }
}
