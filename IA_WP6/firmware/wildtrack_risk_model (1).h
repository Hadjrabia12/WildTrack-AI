#pragma once
// Genere automatiquement : arbre de decision WildTrack AI
// Entrees : x[0]=pir (0/1), x[1]=ldr_raw (0-4095), x[2]=distance_cm (-1 si invalide)
// Sortie  : 0=LOW, 1=MEDIUM, 2=HIGH
static inline int wildtrack_risk_predict(const float *x) {
  if (x[0] <= 0.5000f) {
    return 0;
  } else {
    if (x[2] <= 150.9250f) {
      if (x[2] <= 0.5650f) {
        return 1;
      } else {
        if (x[1] <= 2499.0000f) {
          if (x[2] <= 49.9100f) {
            return 2;
          } else {
            return 1;
          }
        } else {
          if (x[2] <= 149.3500f) {
            return 2;
          } else {
            return 1;
          }
        }
      }
    } else {
      if (x[1] <= 2500.5000f) {
        return 0;
      } else {
        return 1;
      }
    }
  }
}
