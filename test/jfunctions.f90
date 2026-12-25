program test_jfunctions

  ! Compares Jb and Jf to reference values, and tests that the splines are
  ! smooth for negative arguments, where the integrands have logarithmic
  ! singularities.

  use thermalfunctions__kinds, only : wp
  use thermalfunctions__jexact, only : Jb
  use thermalfunctions__jexact, only : Jf
  use thermalfunctions__jspline, only : dJb_spline
  use thermalfunctions__jspline, only : dJf_spline

  implicit none

  ! Reference values, computed with validation/jfunctions_reference.py
  integer, parameter :: num = 14
  real(wp), parameter :: ysq(num) = [  &
    -990.0_wp, -400.0_wp, -77.0_wp, -7.7_wp, -1.0_wp, -0.1_wp, -0.001_wp,  &
    0.0_wp, 0.001_wp, 0.1_wp, 1.0_wp, 10.0_wp, 100.0_wp, 1000.0_wp]
  real(wp), parameter :: Jb_ref(num) = [  &
    1.79130524080359282921950196741355506e+2_wp,  &
    -6.91743900237801625408760009724483011e+1_wp,  &
    -2.66286592167162881268850869702176028e+1_wp,  &
    -2.41525415199862067314069763500417962_wp,  &
    -2.81844526727780151243200213454589373_wp,  &
    -2.2444840499909726572791244551872359_wp,  &
    -2.16546854960062882285021051251788824_wp,  &
    -2.16464646742227638303200739308233581_wp,  &
    -2.16384017318025591372701494364399345_wp,  &
    -2.09654765607231463279687665821796771_wp,  &
    -1.69647556914071917543570757107983816_wp,  &
    -5.00419559213671279664442835387973332e-1_wp,  &
    -2.15099752480531233299175139073811736e-3_wp,  &
    -4.36325770590020187945108172294688515e-12_wp]
  real(wp), parameter :: Jf_ref(num) = [  &
    1.20598250117286173916164404177990313e+2_wp,  &
    -3.3841586630528909348835636943152382e+1_wp,  &
    -3.61942533941636039266777874808347204e+1_wp,  &
    -4.64593425459702200310084600836208705_wp,  &
    -2.38533872669186885548998356771508555_wp,  &
    -1.93672978659788394410392276687638798_wp,  &
    -1.89447719072097488863190243209678526_wp,  &
    -1.89406565899449183515300646894704383_wp,  &
    -1.89365472369199117540947866997132093_wp,  &
    -1.85448752373676436758948672967056511_wp,  &
    -1.56732025479349470575644405102015135_wp,  &
    -4.94542717579990492740425607043232583e-1_wp,  &
    -2.15096587708723984970406855981907361e-3_wp,  &
    -4.36325770590017420402880649474232632e-12_wp]
  ! Allowed relative difference
  real(wp), parameter :: tol = 1.0e-13_wp
  ! Allowed error of the derivatives of the splines
  real(wp), parameter :: tol_slope = 1.0e-3_wp

  real(wp), parameter :: pi = acos(-1.0e0_wp)
  real(wp) :: diff_b
  real(wp) :: diff_f
  real(wp) :: y
  real(wp) :: slope
  integer :: i
  logical :: all_ok

  all_ok = .true.

  write(*,'(a10,2a14)') "ysq", "diff. Jb", "diff. Jf"
  do i = 1, num
    diff_b = abs(Jb(ysq(i)) / Jb_ref(i) - 1.0e0_wp)
    diff_f = abs(Jf(ysq(i)) / Jf_ref(i) - 1.0e0_wp)
    write(*,'(f10.3,2es14.2)') ysq(i), diff_b, diff_f
    all_ok = all_ok .and. (diff_b < tol) .and. (diff_f < tol)
  end do

  ! Splines have to be smooth. Compare the slopes to the high-temperature
  ! expansion. The real part of the cubic term of Jb vanishes for ysq < 0.
  diff_b = 0.0e0_wp
  diff_f = 0.0e0_wp
  do i = 0, 3000
    y = -10.0e0_wp ** (-5.0e0_wp + 3.0e0_wp * i / 3000)
    slope = pi ** 2 / 12.0e0_wp - y / 16.0e0_wp *  &
      (log(abs(y)) - 5.4076e0_wp) - y / 32.0e0_wp
    diff_b = max(diff_b, abs(dJb_spline(y) - slope))
    slope = pi ** 2 / 24.0e0_wp + y / 16.0e0_wp *  &
      (log(abs(y)) - 2.6350e0_wp) + y / 32.0e0_wp
    diff_f = max(diff_f, abs(dJf_spline(y) - slope))
  end do
  write(*,*)
  write(*,*) "Slopes of splines for -0.01 < ysq < -1e-5, max. diff.:"
  write(*,'(a10,2es14.2)') "", diff_b, diff_f
  all_ok = all_ok .and. (diff_b < tol_slope) .and. (diff_f < tol_slope)

  write(*,*)
  if (.not. all_ok) error stop "Test jfunctions failed."
  write(*,*) "Test jfunctions passed."

end program test_jfunctions
