from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Role(Base):
    __tablename__ = "Roles"

    id_rol: Mapped[int] = mapped_column("ID_Rol", Integer, primary_key=True, autoincrement=True)
    nombre_rol: Mapped[str] = mapped_column("Nombre_Rol", String(50), unique=True, nullable=False)
    descripcion: Mapped[str | None] = mapped_column("Descripcion", Text)

    usuarios: Mapped[list["Usuario"]] = relationship(back_populates="rol")


class Usuario(Base):
    __tablename__ = "Usuarios"

    id_usuario: Mapped[int] = mapped_column("ID_Usuario", Integer, primary_key=True, autoincrement=True)
    nombre_completo: Mapped[str] = mapped_column("Nombre_Completo", String(100), nullable=False)
    correo: Mapped[str] = mapped_column("Correo", String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column("Password_Hash", String(255), nullable=False)
    id_rol: Mapped[int | None] = mapped_column("ID_Rol", ForeignKey("Roles.ID_Rol"))
    usa_2fa: Mapped[bool] = mapped_column("Usa_2FA", Boolean, default=False)
    activo: Mapped[bool] = mapped_column("Activo", Boolean, default=True)

    rol: Mapped[Role | None] = relationship(back_populates="usuarios")
    tokens_acceso: Mapped[list["TokenAcceso"]] = relationship(back_populates="usuario")
    recepciones_registradas: Mapped[list["RecepcionSuministro"]] = relationship(
        back_populates="usuario_registro",
        foreign_keys="RecepcionSuministro.id_usuario_registro",
    )
    entregas_registradas: Mapped[list["EntregaNotaVenta"]] = relationship(
        back_populates="usuario_registro",
        foreign_keys="EntregaNotaVenta.id_usuario_registro",
    )
    transferencias_registradas: Mapped[list["TransferenciaInterna"]] = relationship(
        back_populates="usuario_registro",
        foreign_keys="TransferenciaInterna.id_usuario_registro",
    )
    documentos_subidos: Mapped[list["DocumentoSoporte"]] = relationship(
        back_populates="usuario_subida",
        foreign_keys="DocumentoSoporte.id_usuario_subida",
    )
    bitacora_registros: Mapped[list["BitacoraAuditoria"]] = relationship(back_populates="usuario")


class TokenAcceso(Base):
    __tablename__ = "Tokens_Acceso"

    id_token: Mapped[int] = mapped_column("ID_Token", Integer, primary_key=True, autoincrement=True)
    id_usuario: Mapped[int | None] = mapped_column("ID_Usuario", ForeignKey("Usuarios.ID_Usuario"))
    codigo: Mapped[str] = mapped_column("Codigo", String(6), nullable=False)
    fecha_creacion: Mapped[datetime | None] = mapped_column(
        "Fecha_Creacion",
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
    )
    fecha_expiracion: Mapped[datetime] = mapped_column("Fecha_Expiracion", DateTime(timezone=True), nullable=False)
    usado: Mapped[bool] = mapped_column("Usado", Boolean, default=False)

    usuario: Mapped["Usuario | None"] = relationship(back_populates="tokens_acceso")


class Cliente(Base):
    __tablename__ = "Clientes"

    id_cliente: Mapped[int] = mapped_column("ID_Cliente", Integer, primary_key=True, autoincrement=True)
    nombre_empresa: Mapped[str] = mapped_column("Nombre_Empresa", String(150), nullable=False)
    rfc: Mapped[str | None] = mapped_column("RFC", String(20))
    contacto_principal: Mapped[str | None] = mapped_column("Contacto_Principal", String(100))

    ordenes_compra: Mapped[list["OrdenCompraCliente"]] = relationship(back_populates="cliente")


class Bodega(Base):
    __tablename__ = "Bodegas"

    id_bodega: Mapped[int] = mapped_column("ID_Bodega", Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column("Nombre", String(100), nullable=False)

    recepciones_destino: Mapped[list["RecepcionSuministro"]] = relationship(
        back_populates="bodega_destino",
        foreign_keys="RecepcionSuministro.id_bodega_destino",
    )
    inventario_filas: Mapped[list["InventarioPorBodega"]] = relationship(back_populates="bodega")
    entregas_origen: Mapped[list["EntregaNotaVenta"]] = relationship(
        back_populates="bodega_origen",
        foreign_keys="EntregaNotaVenta.id_bodega_origen",
    )
    transferencias_como_origen: Mapped[list["TransferenciaInterna"]] = relationship(
        back_populates="bodega_origen",
        foreign_keys="TransferenciaInterna.id_bodega_origen",
    )
    transferencias_como_destino: Mapped[list["TransferenciaInterna"]] = relationship(
        back_populates="bodega_destino",
        foreign_keys="TransferenciaInterna.id_bodega_destino",
    )


class CatPresentacion(Base):
    __tablename__ = "Cat_Presentaciones"

    id_presentacion: Mapped[int] = mapped_column("ID_Presentacion", Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column("Nombre", String(50), nullable=False)
    capacidad_litros: Mapped[Decimal] = mapped_column("Capacidad_Litros", Numeric(10, 2), nullable=False)

    productos: Mapped[list["Producto"]] = relationship(back_populates="presentacion")


class Producto(Base):
    __tablename__ = "Productos"

    id_producto: Mapped[int] = mapped_column("ID_Producto", Integer, primary_key=True, autoincrement=True)
    sku: Mapped[str] = mapped_column("SKU", String(50), unique=True, nullable=False)
    nombre_base: Mapped[str] = mapped_column("Nombre_Base", String(150), nullable=False)
    id_presentacion: Mapped[int | None] = mapped_column(
        "ID_Presentacion",
        ForeignKey("Cat_Presentaciones.ID_Presentacion"),
    )

    presentacion: Mapped["CatPresentacion | None"] = relationship(back_populates="productos")
    inventario_por_bodega: Mapped[list["InventarioPorBodega"]] = relationship(back_populates="producto")
    detalle_recepciones: Mapped[list["DetalleRecepcion"]] = relationship(back_populates="producto")
    detalle_entregas: Mapped[list["DetalleEntrega"]] = relationship(back_populates="producto")
    detalle_transferencias: Mapped[list["DetalleTransferencia"]] = relationship(back_populates="producto")


class InventarioPorBodega(Base):
    __tablename__ = "Inventario_Por_Bodega"

    id_producto: Mapped[int] = mapped_column(
        "ID_Producto",
        ForeignKey("Productos.ID_Producto"),
        primary_key=True,
    )
    id_bodega: Mapped[int] = mapped_column(
        "ID_Bodega",
        ForeignKey("Bodegas.ID_Bodega"),
        primary_key=True,
    )
    cantidad_actual: Mapped[Decimal | None] = mapped_column(
        "Cantidad_Actual",
        Numeric(10, 2),
        default=Decimal("0"),
    )

    producto: Mapped["Producto"] = relationship(back_populates="inventario_por_bodega")
    bodega: Mapped["Bodega"] = relationship(back_populates="inventario_filas")


class RecepcionSuministro(Base):
    __tablename__ = "Recepciones_Suministro"

    id_recepcion: Mapped[int] = mapped_column("ID_Recepcion", Integer, primary_key=True, autoincrement=True)
    id_bodega_destino: Mapped[int | None] = mapped_column(
        "ID_Bodega_Destino",
        ForeignKey("Bodegas.ID_Bodega"),
    )
    folio_hoja_camion: Mapped[str | None] = mapped_column("Folio_Hoja_Camion", String(100))
    fecha_recepcion: Mapped[datetime | None] = mapped_column(
        "Fecha_Recepcion",
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    id_usuario_registro: Mapped[int | None] = mapped_column(
        "ID_Usuario_Registro",
        ForeignKey("Usuarios.ID_Usuario"),
    )

    bodega_destino: Mapped["Bodega | None"] = relationship(
        back_populates="recepciones_destino",
        foreign_keys=[id_bodega_destino],
    )
    usuario_registro: Mapped["Usuario | None"] = relationship(
        back_populates="recepciones_registradas",
        foreign_keys=[id_usuario_registro],
    )
    detalles: Mapped[list["DetalleRecepcion"]] = relationship(back_populates="recepcion")


class DetalleRecepcion(Base):
    __tablename__ = "Detalle_Recepcion"

    id_detalle: Mapped[int] = mapped_column("ID_Detalle", Integer, primary_key=True, autoincrement=True)
    id_recepcion: Mapped[int | None] = mapped_column(
        "ID_Recepcion",
        ForeignKey("Recepciones_Suministro.ID_Recepcion"),
    )
    id_producto: Mapped[int | None] = mapped_column(
        "ID_Producto",
        ForeignKey("Productos.ID_Producto"),
    )
    cantidad_recibida: Mapped[Decimal] = mapped_column("Cantidad_Recibida", Numeric(10, 2), nullable=False)

    recepcion: Mapped["RecepcionSuministro | None"] = relationship(back_populates="detalles")
    producto: Mapped["Producto | None"] = relationship(back_populates="detalle_recepciones")


class OrdenCompraCliente(Base):
    __tablename__ = "Ordenes_Compra_Cliente"

    id_orden: Mapped[int] = mapped_column("ID_Orden", Integer, primary_key=True, autoincrement=True)
    id_cliente: Mapped[int | None] = mapped_column(
        "ID_Cliente",
        ForeignKey("Clientes.ID_Cliente"),
    )
    folio_orden_cliente: Mapped[str] = mapped_column("Folio_Orden_Cliente", String(100), nullable=False)
    fecha_emision: Mapped[date | None] = mapped_column("Fecha_Emision", Date)
    estado: Mapped[str | None] = mapped_column("Estado", String(50), default="Pendiente")

    cliente: Mapped["Cliente | None"] = relationship(back_populates="ordenes_compra")
    entregas: Mapped[list["EntregaNotaVenta"]] = relationship(back_populates="orden")


class EntregaNotaVenta(Base):
    __tablename__ = "Entregas_NotasVenta"

    id_entrega: Mapped[int] = mapped_column("ID_Entrega", Integer, primary_key=True, autoincrement=True)
    id_orden: Mapped[int | None] = mapped_column(
        "ID_Orden",
        ForeignKey("Ordenes_Compra_Cliente.ID_Orden"),
    )
    id_bodega_origen: Mapped[int | None] = mapped_column(
        "ID_Bodega_Origen",
        ForeignKey("Bodegas.ID_Bodega"),
    )
    folio_nota_venta: Mapped[str | None] = mapped_column("Folio_Nota_Venta", String(100))
    folio_factura: Mapped[str | None] = mapped_column("Folio_Factura", String(100))
    fecha_entrega: Mapped[date] = mapped_column("Fecha_Entrega", Date, nullable=False)
    id_usuario_registro: Mapped[int | None] = mapped_column(
        "ID_Usuario_Registro",
        ForeignKey("Usuarios.ID_Usuario"),
    )

    orden: Mapped["OrdenCompraCliente | None"] = relationship(back_populates="entregas")
    bodega_origen: Mapped["Bodega | None"] = relationship(
        back_populates="entregas_origen",
        foreign_keys=[id_bodega_origen],
    )
    usuario_registro: Mapped["Usuario | None"] = relationship(
        back_populates="entregas_registradas",
        foreign_keys=[id_usuario_registro],
    )
    detalles: Mapped[list["DetalleEntrega"]] = relationship(back_populates="entrega")
    documentos: Mapped[list["DocumentoSoporte"]] = relationship(back_populates="entrega")


class DetalleEntrega(Base):
    __tablename__ = "Detalle_Entrega"

    id_detalle: Mapped[int] = mapped_column("ID_Detalle", Integer, primary_key=True, autoincrement=True)
    id_entrega: Mapped[int | None] = mapped_column(
        "ID_Entrega",
        ForeignKey("Entregas_NotasVenta.ID_Entrega"),
    )
    id_producto: Mapped[int | None] = mapped_column(
        "ID_Producto",
        ForeignKey("Productos.ID_Producto"),
    )
    cantidad_entregada: Mapped[Decimal] = mapped_column("Cantidad_Entregada", Numeric(10, 2), nullable=False)

    entrega: Mapped["EntregaNotaVenta | None"] = relationship(back_populates="detalles")
    producto: Mapped["Producto | None"] = relationship(back_populates="detalle_entregas")


class TransferenciaInterna(Base):
    __tablename__ = "Transferencias_Internas"

    id_transferencia: Mapped[int] = mapped_column("ID_Transferencia", Integer, primary_key=True, autoincrement=True)
    id_bodega_origen: Mapped[int | None] = mapped_column(
        "ID_Bodega_Origen",
        ForeignKey("Bodegas.ID_Bodega"),
    )
    id_bodega_destino: Mapped[int | None] = mapped_column(
        "ID_Bodega_Destino",
        ForeignKey("Bodegas.ID_Bodega"),
    )
    fecha_transferencia: Mapped[datetime | None] = mapped_column(
        "Fecha_Transferencia",
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    estado: Mapped[str | None] = mapped_column("Estado", String(50), default="En Tránsito")
    id_usuario_registro: Mapped[int | None] = mapped_column(
        "ID_Usuario_Registro",
        ForeignKey("Usuarios.ID_Usuario"),
    )

    bodega_origen: Mapped["Bodega | None"] = relationship(
        back_populates="transferencias_como_origen",
        foreign_keys=[id_bodega_origen],
    )
    bodega_destino: Mapped["Bodega | None"] = relationship(
        back_populates="transferencias_como_destino",
        foreign_keys=[id_bodega_destino],
    )
    usuario_registro: Mapped["Usuario | None"] = relationship(
        back_populates="transferencias_registradas",
        foreign_keys=[id_usuario_registro],
    )
    detalles: Mapped[list["DetalleTransferencia"]] = relationship(back_populates="transferencia")


class DetalleTransferencia(Base):
    __tablename__ = "Detalle_Transferencia"

    id_detalle: Mapped[int] = mapped_column("ID_Detalle", Integer, primary_key=True, autoincrement=True)
    id_transferencia: Mapped[int | None] = mapped_column(
        "ID_Transferencia",
        ForeignKey("Transferencias_Internas.ID_Transferencia"),
    )
    id_producto: Mapped[int | None] = mapped_column(
        "ID_Producto",
        ForeignKey("Productos.ID_Producto"),
    )
    cantidad: Mapped[Decimal] = mapped_column("Cantidad", Numeric(10, 2), nullable=False)

    transferencia: Mapped["TransferenciaInterna | None"] = relationship(back_populates="detalles")
    producto: Mapped["Producto | None"] = relationship(back_populates="detalle_transferencias")


class DocumentoSoporte(Base):
    __tablename__ = "Documentos_Soporte"

    id_documento: Mapped[int] = mapped_column("ID_Documento", Integer, primary_key=True, autoincrement=True)
    id_entrega: Mapped[int | None] = mapped_column(
        "ID_Entrega",
        ForeignKey("Entregas_NotasVenta.ID_Entrega"),
    )
    tipo_documento: Mapped[str | None] = mapped_column("Tipo_Documento", String(100))
    url_archivo: Mapped[str] = mapped_column("URL_Archivo", Text, nullable=False)
    validado: Mapped[bool] = mapped_column("Validado", Boolean, default=False)
    id_usuario_subida: Mapped[int | None] = mapped_column(
        "ID_Usuario_Subida",
        ForeignKey("Usuarios.ID_Usuario"),
    )

    entrega: Mapped["EntregaNotaVenta | None"] = relationship(back_populates="documentos")
    usuario_subida: Mapped["Usuario | None"] = relationship(
        back_populates="documentos_subidos",
        foreign_keys=[id_usuario_subida],
    )


class BitacoraAuditoria(Base):
    __tablename__ = "Bitacora_Auditoria"

    id_registro: Mapped[int] = mapped_column("ID_Registro", Integer, primary_key=True, autoincrement=True)
    id_usuario: Mapped[int | None] = mapped_column("ID_Usuario", ForeignKey("Usuarios.ID_Usuario"))
    fecha_hora: Mapped[datetime | None] = mapped_column(
        "Fecha_Hora",
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    accion: Mapped[str] = mapped_column("Accion", String(50), nullable=False)
    tabla_afectada: Mapped[str] = mapped_column("Tabla_Afectada", String(100), nullable=False)
    id_registro_afectado: Mapped[int | None] = mapped_column("ID_Registro_Afectado", Integer)
    detalle_cambio: Mapped[str | None] = mapped_column("Detalle_Cambio", Text)

    usuario: Mapped["Usuario | None"] = relationship(back_populates="bitacora_registros")
