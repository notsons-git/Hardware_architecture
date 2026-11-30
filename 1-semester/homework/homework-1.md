[![← Главная](https://img.shields.io/badge/←-ГЛАВНАЯ-20252B?style=flat-square)](../../README.md)

---

# Вариант 11

## 1. Проверить логическое выражение при $X = 1$

$$
\overline{(X > 2) \lor (X < 2)} \lor (X > 4)
$$

Подставим $X = 1$:

$$
\overline{(1 > 2) \lor (1 < 2)} \lor (1 > 4)
$$

$$
\overline{0 \lor 1} \lor 0
= \overline{1} \lor 0
= 0
$$

**Ответ: 0.**

## 2. Записать высказывание логической формулой

Обозначим:

- $A$ — любая медиана треугольника не является высотой и биссектрисой;
- $B$ — треугольник равнобедренный;
- $C$ — треугольник равносторонний.

Слово «если» означает импликацию, а «и» — конъюнкцию. Отрицания относятся к признакам равнобедренного и равностороннего треугольника.

$$
\boxed{A \to (\overline B \land \overline C)}
$$

## 3. Упростить логическое выражение

$$
(\overline{Y} \land (\overline{X} \land \overline{Z}))
\to
(\overline{(Z \land \overline{X})} \lor Y)
$$

Если левая часть импликации равна $1$, то $Y=0$, $X=0$ и $Z=0$.

Тогда:

$$
\overline{(Z \land \overline X)} \lor Y
=
\overline{(0 \land 1)} \lor 0
=
1
$$

Если левая часть равна $0$, вся импликация также равна $1$.

**Ответ: $1$ (тождественно истинное выражение).**

Таблица истинности:

| X | Y | Z | Результат |
|---|---|---|---|
| 0 | 0 | 0 | 1 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |

## 4. Упростить логическое выражение

$$
(B \lor \overline{A}) \land (\overline{B} \lor A) \land \overline{B}
$$

Так как в выражении есть множитель $\overline B$, то при $B=0$:

$$
(0 \lor \overline A) \land (1 \lor A) \land 1
$$

$$
= \overline A \land 1 \land 1
= \overline A
$$

С учётом множителя $\overline B$:

$$
\boxed{\overline A \land \overline B}
$$

Таблица истинности:

| A | B | Результат |
|---|---|---|
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 0 |

## 5. Упростить логическое выражение

$$
((\overline{X} \land \overline{Y}) \lor (X \land \overline{X}))
\lor
\overline{(X \to Y)}
$$

Используем тождества:

$$
X \land \overline X = 0
$$

$$
\overline{(X \to Y)} = X \land \overline Y
$$

Подставим:

$$
(\overline X \land \overline Y) \lor 0
\lor (X \land \overline Y)
$$

Вынесем общий множитель $\overline Y$:

$$
\overline Y \land (\overline X \lor X)
$$

Так как $\overline X \lor X = 1$, получаем:

$$
\boxed{\overline Y}
$$

Таблица истинности:

| X | Y | Результат |
|---|---|---|
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

---

## Итоговые ответы

| № | Ответ |
|---|---|
| 1 | $0$ |
| 2 | $A \to (\overline B \land \overline C)$ |
| 3 | $1$ |
| 4 | $\overline A \land \overline B$ |
| 5 | $\overline Y$ |
