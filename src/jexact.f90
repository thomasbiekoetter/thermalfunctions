module thermalfunctions__jexact

  use thermalfunctions__kinds, only : wp

  implicit none

  private

  public :: Jb
  public :: Jf

  real(wp), parameter :: pi = acos(-1.0e0_wp)

contains

  function Jb(ysq) result(res)

    real(wp), intent(in) :: ysq
    real(wp) :: res

    res = J_integral(ysq, fermion=.false.)

  end function Jb

  function Jf(ysq) result(res)

    real(wp), intent(in) :: ysq
    real(wp) :: res

    res = J_integral(ysq, fermion=.true.)

  end function Jf

  ! Integral from 0 to infinity of the real part of
  !   x ** 2 * log(1 - exp(-z)) for bosons,
  !  -x ** 2 * log(1 + exp(-z)) for fermions,
  ! where z = sqrt(zsq) and zsq = x ** 2 + ysq.
  !
  ! For zsq < 0, z = i * theta is imaginary, and the logarithms are
  ! log|2 * sin(theta / 2)| and log|2 * cos(theta / 2)|. They are singular at
  ! theta = 0, 2 * pi, 4 * pi, ... (bosons) and theta = pi, 3 * pi, ...
  ! (fermions). The integral is split at these points, and each part is
  ! computed with a tanh-sinh rule, which can handle singularities at the end
  ! points. An adaptive integrator can miss parts of narrow singularities, and
  ! then the result is not a smooth function of ysq.
  function J_integral(ysq, fermion) result(res)

    real(wp), intent(in) :: ysq
    logical, intent(in) :: fermion
    real(wp) :: res

    ! Lengths of the parts after the last singularity, where the integrand
    ! falls off exponentially
    real(wp), parameter :: lengths(3) = [1.0e0_wp, 9.0e0_wp, 9.0e1_wp]

    real(wp) :: theta_0
    real(wp) :: theta
    real(wp) :: theta_max
    ! End points of the current part, and the values of zsq there
    real(wp) :: x1
    real(wp) :: x2
    real(wp) :: zsq1
    real(wp) :: zsq2
    integer :: n

    res = 0.0e0_wp
    x1 = 0.0e0_wp
    zsq1 = ysq

    if (ysq < 0.0e0_wp) then

      theta_max = sqrt(-ysq)
      theta_0 = 0.0e0_wp
      if (fermion) theta_0 = pi

      if (theta_max > theta_0) then
        do n = int((theta_max - theta_0) / (2.0e0_wp * pi)), 0, -1
          theta = theta_0 + 2.0e0_wp * pi * n
          x2 = sqrt(max(-ysq - theta ** 2, 0.0e0_wp))
          zsq2 = -theta ** 2
          res = res + tanh_sinh(x1, x2, zsq1, zsq2, fermion)
          x1 = x2
          zsq1 = zsq2
        end do
      end if

      ! For bosons, zsq = 0 is the last singularity. For fermions, the
      ! integrand is finite but not smooth there.
      if (fermion) then
        res = res + tanh_sinh(x1, theta_max, zsq1, 0.0e0_wp, fermion)
        x1 = theta_max
        zsq1 = 0.0e0_wp
      end if

    end if

    do n = 1, size(lengths)
      x2 = x1 + lengths(n)
      zsq2 = zsq1 + lengths(n) * (x1 + x2)
      res = res + tanh_sinh(x1, x2, zsq1, zsq2, fermion)
      x1 = x2
      zsq1 = zsq2
    end do

  end function J_integral

  ! Integral of the integrand of J_integral from x1 to x2
  function tanh_sinh(x1, x2, zsq1, zsq2, fermion) result(res)

    real(wp), intent(in) :: x1
    real(wp), intent(in) :: x2
    real(wp), intent(in) :: zsq1
    real(wp), intent(in) :: zsq2
    logical, intent(in) :: fermion
    real(wp) :: res

    ! Step size and range, second values for quadruple precision
    logical, parameter :: is_double = precision(1.0e0_wp) < 20
    real(wp), parameter :: step = merge(1.0e0_wp / 16, 1.0e0_wp / 32, is_double)
    integer, parameter :: num = merge(56, 136, is_double)

    real(wp) :: t
    real(wp) :: s
    real(wp) :: weight
    real(wp) :: dist
    real(wp) :: x
    real(wp) :: zsq
    integer :: i

    res = 0.0e0_wp
    if (x2 <= x1) return

    do i = -num, num
      t = i * step
      s = 0.5e0_wp * pi * sinh(t)
      weight = 0.25e0_wp * pi * cosh(t) / cosh(s) ** 2
      ! Distance to the closer end point. zsq is computed from its value at
      ! this end point to avoid cancellations if zsq = 0 there.
      dist = (x2 - x1) / (1.0e0_wp + exp(2.0e0_wp * abs(s)))
      if (i < 0) then
        x = x1 + dist
        zsq = zsq1 + dist * (x1 + x)
      else
        x = x2 - dist
        zsq = zsq2 - dist * (x2 + x)
      end if
      res = res + weight * x ** 2 * log_term(zsq, fermion)
    end do
    res = res * step * (x2 - x1)

  end function tanh_sinh

  ! Real part of log(1 - exp(-z)) for bosons and -log(1 + exp(-z)) for
  ! fermions, with z = sqrt(zsq)
  function log_term(zsq, fermion) result(res)

    real(wp), intent(in) :: zsq
    logical, intent(in) :: fermion
    real(wp) :: res

    real(wp) :: z

    z = sqrt(abs(zsq))
    if (fermion) then
      if (zsq >= 0.0e0_wp) then
        res = -log_1p(exp(-z))
      else
        res = -log(max(abs(2.0e0_wp * cos(z / 2.0e0_wp)), tiny(z)))
      end if
    else
      if (zsq >= 1.0e0_wp) then
        res = log_1p(-exp(-z))
      else if (zsq >= 0.0e0_wp) then
        ! Same, but accurate for small z
        res = log(max(2.0e0_wp * sinh(z / 2.0e0_wp), tiny(z))) - z / 2.0e0_wp
      else
        res = log(max(abs(2.0e0_wp * sin(z / 2.0e0_wp)), tiny(z)))
      end if
    end if

  end function log_term

  ! log(1 + x), also accurate for small x, where 1 + x loses the digits of x.
  ! Follows from atanh(y) = log((1 + y) / (1 - y)) / 2 with y = x / (2 + x).
  function log_1p(x) result(res)

    real(wp), intent(in) :: x
    real(wp) :: res

    res = 2.0e0_wp * atanh(x / (2.0e0_wp + x))

  end function log_1p

end module thermalfunctions__jexact
