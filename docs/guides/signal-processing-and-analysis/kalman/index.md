{.category-title .category-graph}
# Kalman filters

{.lead}
State estimation from noisy measurements: the Bayes filter, the Kalman filter and its nonlinear variants, particle filters and smoothers. Read in order; each page takes about ten minutes. Condensed from the open book Kalman and Bayesian Filters in Python.

::::{grid} 1 2 4 4
:gutter: 4
:margin: 4 0 0 0

:::{grid-item-card} 1. Discrete Bayes filter
:link: discrete-bayes
:link-type: doc
:img-top: /_static/thumbnails/discrete-bayes.svg
:img-alt: A row of corridor cells with doors and a cart, under a bar chart of belief that peaks over the doors and a tall bar over the cart's cell.
:class-card: category-card series-card
:::

:::{grid-item-card} 2. One-dimensional Kalman filter
:link: kalman-filter-1d
:link-type: doc
:img-top: /_static/thumbnails/kalman-filter-1d.svg
:img-alt: Three bell curves on one axis: a wide prior, a narrower measurement, and a taller, narrower posterior between them.
:class-card: category-card series-card
:::

:::{grid-item-card} 3. Multivariate Kalman filter
:link: multivariate-kalman
:link-type: doc
:img-top: /_static/thumbnails/multivariate-kalman.svg
:img-alt: A tilted covariance ellipse around a point on the position-velocity plane, shrinking to a smaller ellipse after an update, beside a track of noisy measurements and a smooth estimate.
:class-card: category-card series-card
:::

:::{grid-item-card} 4. Designing and tuning Kalman filters
:link: tuning-kalman-filters
:link-type: doc
:img-top: /_static/thumbnails/tuning-kalman-filters.svg
:img-alt: A step in a signal tracked by three filter estimates: one that lags, one that follows closely, and one that is noisy.
:class-card: category-card series-card
:::

:::{grid-item-card} 5. Nonlinear filtering: EKF and UKF
:link: nonlinear-filters
:link-type: doc
:img-top: /_static/thumbnails/nonlinear-filters.svg
:img-alt: A curved arc of points with an ellipse that spans the bend, and five marked sigma points along the arc.
:class-card: category-card series-card
:::

:::{grid-item-card} 6. Particle filters
:link: particle-filters
:link-type: doc
:img-top: /_static/thumbnails/particle-filters.svg
:img-alt: Cloud of dots clustered around a vehicle marker, with larger dots near the vehicle and four beacons at the corners.
:class-card: category-card series-card
:::

:::{grid-item-card} 7. Smoothing
:link: smoothing
:link-type: doc
:img-top: /_static/thumbnails/smoothing.svg
:img-alt: Noisy position readings with a jagged filter estimate and a smooth Rauch-Tung-Striebel estimate that follows the true track closely.
:class-card: category-card series-card
:::
::::

```{toctree}
:hidden:

discrete-bayes
kalman-filter-1d
multivariate-kalman
tuning-kalman-filters
nonlinear-filters
particle-filters
smoothing
```
