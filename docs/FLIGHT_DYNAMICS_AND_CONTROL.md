# Mô hình Toán học Động lực học 6-DoF & Điều khiển Bay Quadcopter F450

Tài liệu này trình bày đầy đủ hệ phương trình động lực học 6 bậc tự do (**6-DoF Newton–Euler**), phép biến đổi ma trận quay Euler Z-Y-X, cấu trúc điều khiển **Cascaded PID** và **Motor Mixer** được áp dụng cho nền tảng Quadcopter F450 cấu hình chữ X trong đề tài `12-SV-2026-ĐT02`.

<p align="center">
  <img src="images/quadcopter_6dof_frames.png" alt="Hệ quy chiếu 6-DoF NED và Body Quadcopter F450" width="96%" />
</p>

---

## 1. Hệ trục Quy chiếu Không gian (Chuẩn Hàng không NED)

1. **Hệ quy chiếu Quán tính Trái Đất $\{E\} = \{O_E, x_E, y_E, z_E\}$ (North–East–Down):**
   - Gốc $O_E$ cố định tại điểm cất cánh / Trạm mặt đất GCS.
   - $x_E$: hướng Bắc; $y_E$: hướng Đông; $z_E$: thẳng đứng hướng xuống theo véc-tơ gia tốc trọng trường $\mathbf{g} = [0, 0, g]^T$ ($g = 9.81\text{ m/s}^2$).
   - Dùng làm hệ quy chiếu tuyệt đối cho tọa độ WGS84 từ **GPS U-blox NEO-6M** và chế độ tự động trở về điểm xuất phát (**Return-to-Home — RTH**).

2. **Hệ quy chiếu Gắn liền Thân Drone $\{B\} = \{O_B, x_B, y_B, z_B\}$:**
   - Gốc $O_B$ đặt tại trọng tâm khối lượng (**Center of Gravity — CoG**) nằm đối xứng giữa Tầng 1 và Tầng 2.
   - $x_B$: hướng mũi tiến; $y_B$: hướng sang phải; $z_B$: vuông góc mặt phẳng cánh quạt hướng xuống.
   - Ghi nhận trực tiếp vận tốc góc $\boldsymbol{\omega}_B = [p, q, r]^T$ và gia tốc từ cảm biến quán tính 6 trục **IMU ICM-42688-P**.

---

## 2. Ma trận Quay Euler Z-Y-X & Động học Góc (Eq. 1.2 – 1.3)

Với bộ góc Euler $\boldsymbol{\eta} = [\phi, \theta, \psi]^T$ lần lượt là **Roll** (quanh $x_B$), **Pitch** (quanh $y_B$), và **Yaw** (quanh $z_B$), ma trận chuyển đổi từ hệ thân $\{B\}$ sang hệ quán tính $\{E\}$ là:

$$\mathbf{R}_{B \to E} = \mathbf{R}_z(\psi)\,\mathbf{R}_y(\theta)\,\mathbf{R}_x(\phi)$$

$$\mathbf{R}_{B \to E} =
\begin{bmatrix}
c\theta\,c\psi & s\phi\,s\theta\,c\psi - c\phi\,s\psi & c\phi\,s\theta\,c\psi + s\phi\,s\psi \\
c\theta\,s\psi & s\phi\,s\theta\,s\psi + c\phi\,c\psi & c\phi\,s\theta\,s\psi - s\phi\,c\psi \\
-s\theta & s\phi\,c\theta & c\phi\,c\theta
\end{bmatrix} \tag{1.2}$$

*(với $c(\cdot) = \cos(\cdot)$, $s(\cdot) = \sin(\cdot)$)*

Quan hệ giữa tốc độ biến thiên góc Euler $\dot{\boldsymbol{\eta}}$ và tốc độ góc thân $\boldsymbol{\omega}_B = [p, q, r]^T$:

$$\begin{bmatrix} \dot{\phi} \\ \dot{\theta} \\ \dot{\psi} \end{bmatrix} =
\begin{bmatrix}
1 & \sin\phi\tan\theta & \cos\phi\tan\theta \\
0 & \cos\phi & -\sin\phi \\
0 & \dfrac{\sin\phi}{\cos\theta} & \dfrac{\cos\phi}{\cos\theta}
\end{bmatrix}
\begin{bmatrix} p \\ q \\ r \end{bmatrix} \tag{1.3}$$

---

## 3. Mô hình Lực nâng & Mô-men Động cơ Chữ X (Eq. 1.1, 1.4 – 1.5)

Tổng lực nâng khí động học tĩnh của 4 cánh quạt `1045` ($D = 0.254\text{ m}$):

$$T_{\text{total}} = \sum_{i=1}^{4} T_i = 4 \cdot C_T \cdot \rho \cdot n^2 \cdot D^4 \tag{1.1}$$

Mỗi động cơ không chổi than `2212 920KV` quay ở vận tốc góc $\omega_i$ sinh ra lực nâng $F_i$ và mô-men cản $M_i$:

$$F_i = k_T\,\omega_i^2, \qquad M_i = k_M\,\omega_i^2 \tag{1.4}$$

Với cấu hình chữ X có chiều dài cánh tay đòn $l = 0.225\text{ m}$ (`M1/M3` quay **CCW**, `M2/M4` quay **CW**), ánh xạ từ vận tốc 4 động cơ sang lực nâng tổng và 3 mô-men điều khiển quanh trục thân:

$$\begin{bmatrix} T_{\text{total}} \\ \tau_{\phi} \\ \tau_{\theta} \\ \tau_{\psi} \end{bmatrix} =
\begin{bmatrix}
k_T & k_T & k_T & k_T \\
-\frac{l}{\sqrt{2}}k_T & -\frac{l}{\sqrt{2}}k_T & \frac{l}{\sqrt{2}}k_T & \frac{l}{\sqrt{2}}k_T \\
-\frac{l}{\sqrt{2}}k_T & \frac{l}{\sqrt{2}}k_T & \frac{l}{\sqrt{2}}k_T & -\frac{l}{\sqrt{2}}k_T \\
-k_M & k_M & -k_M & k_M
\end{bmatrix}
\begin{bmatrix} \omega_1^2 \\ \omega_2^2 \\ \omega_3^2 \\ \omega_4^2 \end{bmatrix} \tag{1.5}$$

---

## 4. Hệ Phương trình Vi phân Chuyển động 6-DoF Newton–Euler (Eq. 1.6 – 1.7)

### 4.1. Chuyển động tịnh tiến trong hệ quán tính $\{E\}$

$$\begin{aligned}
\ddot{x} &= -\frac{T_{\text{total}}}{m}\left(\cos\phi\sin\theta\cos\psi + \sin\phi\sin\psi\right) \\
\ddot{y} &= -\frac{T_{\text{total}}}{m}\left(\cos\phi\sin\theta\sin\psi - \sin\phi\cos\psi\right) \\
\ddot{z} &= g - \frac{T_{\text{total}}}{m}\cos\phi\cos\theta
\end{aligned} \tag{1.6}$$

### 4.2. Chuyển động quay trong hệ gắn liền thân $\{B\}$

Do cấu trúc 2 tầng được bố trí đối xứng qua trục tâm F450 ($I_{xx} \approx I_{yy}$, các thành phần quán tính chéo $I_{xy} = I_{yz} = I_{xz} \approx 0$):

$$\begin{aligned}
\dot{p} &= \frac{(I_{yy} - I_{zz})\,q\,r + \tau_{\phi}}{I_{xx}} \\
\dot{q} &= \frac{(I_{zz} - I_{xx})\,p\,r + \tau_{\theta}}{I_{yy}} \\
\dot{r} &= \frac{(I_{xx} - I_{yy})\,p\,q + \tau_{\psi}}{I_{zz}}
\end{aligned} \tag{1.7}$$

---

## 5. Bộ điều khiển PID Tầng kép & Ma trận Trộn xung (Eq. 3.1 – 3.2)

Phương trình PID miền thời gian liên tục và dạng rời rạc thực thi trên vi điều khiển `STM32F405`:

$$u(t) = K_p\,e(t) + K_i \int_0^t e(\tau)\,d\tau + K_d \frac{de(t)}{dt} \tag{3.1a}$$

$$u[k] = K_p\,e[k] + K_i\,T_s \sum_{j=0}^{k} e[j] + K_d \frac{e[k] - e[k-1]}{T_s} \tag{3.1b}$$

Khối **Motor Mixer** phân bổ các đại lượng điều khiển thành 4 xung số **DShot600** cấp xuống ESC RuiBet 55A:

$$\begin{aligned}
\text{PWM}_1\ (\text{FR, CCW}) &= U_{\text{throttle}} - U_{\text{pitch}} - U_{\text{roll}} - U_{\text{yaw}} \\
\text{PWM}_2\ (\text{RR, CW})  &= U_{\text{throttle}} + U_{\text{pitch}} - U_{\text{roll}} + U_{\text{yaw}} \\
\text{PWM}_3\ (\text{RL, CCW}) &= U_{\text{throttle}} + U_{\text{pitch}} + U_{\text{roll}} - U_{\text{yaw}} \\
\text{PWM}_4\ (\text{FL, CW})  &= U_{\text{throttle}} - U_{\text{pitch}} + U_{\text{roll}} + U_{\text{yaw}}
\end{aligned} \tag{3.2}$$

> Xem bộ tham số PID thực tế (`P/I/D`, Gyro LPF `42 Hz`, Static Notch `84.3 Hz`) tại [`flight_controller/FLIGHT_CONTROLLER_TUNING.md`](../flight_controller/FLIGHT_CONTROLLER_TUNING.md).
