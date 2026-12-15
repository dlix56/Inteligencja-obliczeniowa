library(readxl)

d29 <- read_excel("Przykład_TSP_29.xlsx")
d48 <- read_excel("Dane_TSP_48.xlsx")
d76 <- read_excel("Dane_TSP_76.xlsx")
d127 <- read_excel("Dane_TSP_127.xlsx")

d29 <- as.matrix(d29[, -1])
d48 <- as.matrix(d48[, -1])
d76 <- as.matrix(d76[, -1])
d127 <- as.matrix(d127[, -1])

d29 <- apply(d29, 2, as.numeric)
d48 <- apply(d48, 2, as.numeric)
d76 <- apply(d76, 2, as.numeric)
d127 <- apply(d127, 2, as.numeric)

diag(d29) <- 0
diag(d48) <- 0
diag(d76) <- 0
diag(d127) <- 0

tour_length <- function(tour, d)
{
  n <- length(tour)
  suma <- 0
  
  for(i in 1:(n - 1))
  {
    suma <- suma + d[tour[i], tour[i + 1]]
  }
  
  suma <- suma + d[tour[n], tour[1]]
  
  return(suma)
}

nearest_neighbor <- function(d, start)
{
  n <- nrow(d)
  
  tour <- c(start)
  unvisited <- setdiff(1:n, start)
  current <- start
  
  while(length(unvisited) > 0)
  {
    distances <- d[current, unvisited]
    next_city <- unvisited[which.min(distances)]
    
    tour <- c(tour, next_city)
    unvisited <- setdiff(unvisited, next_city)
    current <- next_city
  }
  
  return(tour)
}

tour29 <- nearest_neighbor(d29, 1)
wynik29 <- tour_length(tour29, d29)

print(tour29)
print(wynik29)

punkt_kontrolny <- 770

print(paste("NN:", wynik29))
print(paste("Punkt kontrolny:", punkt_kontrolny))
print(paste("Różnica:", wynik29 - punkt_kontrolny))

wyniki_NN <- function(d)
{
  n <- nrow(d)
  
  dlugosci <- numeric(n)
  trasy <- vector("list", n)
  
  czas_start <- Sys.time()
  
  for(start in 1:n)
  {
    trasy[[start]] <- nearest_neighbor(d, start)
    dlugosci[start] <- tour_length(trasy[[start]], d)
  }
  
  czas_koniec <- Sys.time()
  
  czas <- as.numeric(
    difftime(czas_koniec, czas_start, units = "secs")
  )
  
  najlepszy_start <- which.min(dlugosci)
  
  return(list(
    min = min(dlugosci),
    srednia = mean(dlugosci),
    max = max(dlugosci),
    czas = czas,
    najlepszy_start = najlepszy_start,
    najlepsza_dlugosc = dlugosci[najlepszy_start],
    najlepsza_trasa = trasy[[najlepszy_start]]
  ))
}

wynik48 <- wyniki_NN(d48)
wynik76 <- wyniki_NN(d76)
wynik127 <- wyniki_NN(d127)

wyniki <- data.frame(
  instancja = c(48, 76, 127),
  min = c(
    wynik48$min,
    wynik76$min,
    wynik127$min
  ),
  srednia = c(
    wynik48$srednia,
    wynik76$srednia,
    wynik127$srednia
  ),
  max = c(
    wynik48$max,
    wynik76$max,
    wynik127$max
  ),
  czas = c(
    wynik48$czas,
    wynik76$czas,
    wynik127$czas
  ),
  najlepszy_start = c(
    wynik48$najlepszy_start,
    wynik76$najlepszy_start,
    wynik127$najlepszy_start
  ),
  najlepsza_dlugosc = c(
    wynik48$najlepsza_dlugosc,
    wynik76$najlepsza_dlugosc,
    wynik127$najlepsza_dlugosc
  )
)

print(wyniki)

print(wynik48$najlepsza_trasa)
print(wynik76$najlepsza_trasa)
print(wynik127$najlepsza_trasa)

write.csv(wyniki, "wyniki_NN.csv", row.names = FALSE)

write.csv(
  data.frame(miasto = wynik48$najlepsza_trasa),
  "najlepsza_trasa_48.csv",
  row.names = FALSE
)

write.csv(
  data.frame(miasto = wynik76$najlepsza_trasa),
  "najlepsza_trasa_76.csv",
  row.names = FALSE
)

write.csv(
  data.frame(miasto = wynik127$najlepsza_trasa),
  "najlepsza_trasa_127.csv",
  row.names = FALSE
)