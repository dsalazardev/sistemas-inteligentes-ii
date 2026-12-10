# Primer examen parcial Sistemas Inteligentes II 

Jorge Alberto Jaramillo Garz´on 

Universidad de Caldas 

- 1) ( **1.0** ) Implemente validaci´on cruzada k-fold ( **sin librer´ıas** ) y eval´ue en la base de datos Iris el resultado de clasificar las clases versicolor vs virginica con todas las caracter´ısticas. Entrene y compare un clasificador Naive Bayes con distribuci´on gaussiana y un clasificador por m´ınimos cuadrados con regularizaci´on tipo _ridge_ ( _λ_ ). En cada fold: estandarice usando solo el conjunto de entrenamiento y reporte: accuracy, matriz de confusi´on promedio y varianza entre folds. Pruebe _k ∈{_ 2 _,_ 5 _,_ 10 _}_ y discuta el balance entre varianza y costo computacional. 

- 2) ( **1.0** ) Implemente el clasificador K-NN sobre la base de datos _Iris_ (usando las cuatro caracter´ısticas y las tres clases) e investigue su desempe˜no mediante el m´etodo de _bootstrapping_ a medida que se aumenta el n´umero de vecinos empleado. Concluya al respecto, se˜nalando adem´as qu´e valores de _k_ producen sobreajuste y qu´e valores producen subajuste, justificando con ejemplos de sus gr´aficas. 

- 3) ( **1.0** ) Compare y contraste los tres clasificadores vistos en clase (geom´etrico, bayesiano y K-NN) seg´un los siguientes criterios: ¿Qu´e suposiciones hace cada uno de los modelos? ¿Cu´ales son sus requerimientos de entrenamiento en t´erminos de tiempo de c´omputo y memoria? ¿C´omo cambiar´a el desempe˜no de cada uno cuando se aumenta el n´umero de dimensiones del espacio de caracter´ısticas? Relacione cada clasificador con un ejemplo realista de aplicaci´on (puede ser del contexto colombiano o de su experiencia personal). 

- 4) ( **2.0** ) En la siguiente clase se realizar´a un ejercicio individual en el que cada estudiante deber´a resolver una modificaci´on conceptual o metodol´ogica sobre su propio notebook. La pregunta ser´a diferente para cada estudiante y deber´a resolverse en tiempo real, explicando las decisiones tomadas. 

**Formato de entrega:** se debe entregar un notebook de Jupyter con c´odigo, salidas y comentarios personales. 

