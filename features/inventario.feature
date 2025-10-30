Feature: Gestión de inventario
  Como usuario de la API
  Quiero crear, listar, actualizar y eliminar productos
  Para administrar el inventario correctamente

  Scenario: Crear producto exitosamente
    Given la API de inventario está inicializada
    When creo un producto con nombre "Lapicero", precio 2.5 y stock 3
    Then la respuesta debe ser codigo 201
    And el cuerpo contiene el nombre "Lapicero"

  Scenario: Error al crear producto por campos faltantes
    Given la API de inventario está inicializada
    When creo un producto solo con nombre "Cuaderno"
    Then la respuesta debe ser codigo 400

  Scenario: Listar productos con paginación
    Given la API de inventario está inicializada
    And existen 12 productos de prueba
    When consulto la lista de productos pagina 2 con 5 por pagina
    Then la respuesta debe ser codigo 200
    And el listado debe tener 5 elementos

  Scenario: Actualizar stock de un producto
    Given la API de inventario está inicializada
    And existe el producto "Borrador" con stock 2
    When actualizo el stock a 7
    Then la respuesta debe ser codigo 200
    And el stock en la respuesta es 7

  Scenario: Eliminar un producto inexistente
    Given la API de inventario está inicializada
    When elimino el producto con id 9999
    Then la respuesta debe ser codigo 404
