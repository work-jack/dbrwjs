/* eslint-disable @typescript-eslint/no-namespace */
declare namespace kakao.maps {
  class LatLng {
    constructor(lat: number, lng: number)
    getLat(): number
    getLng(): number
  }

  class LatLngBounds {
    constructor(sw?: LatLng, ne?: LatLng)
    getSouthWest(): LatLng
    getNorthEast(): LatLng
    extend(latlng: LatLng): void
  }

  interface MapOptions {
    center: LatLng
    level?: number
  }

  class Map {
    constructor(container: HTMLElement, options: MapOptions)
    setCenter(latlng: LatLng): void
    getCenter(): LatLng
    setLevel(level: number): void
    getLevel(): number
    getBounds(): LatLngBounds
    relayout(): void
  }

  interface MarkerOptions {
    position: LatLng
    map?: Map
    title?: string
    image?: MarkerImage
  }

  class Marker {
    constructor(options: MarkerOptions)
    setMap(map: Map | null): void
    getPosition(): LatLng
    setPosition(position: LatLng): void
  }

  class Size {
    constructor(width: number, height: number)
  }

  class Point {
    constructor(x: number, y: number)
  }

  interface MarkerImageOptions {
    offset?: Point
  }

  class MarkerImage {
    constructor(src: string, size: Size, options?: MarkerImageOptions)
  }

  interface InfoWindowOptions {
    content: string | HTMLElement
    removable?: boolean
  }

  class InfoWindow {
    constructor(options: InfoWindowOptions)
    open(map: Map, marker: Marker): void
    close(): void
    setContent(content: string | HTMLElement): void
  }

  interface CustomOverlayOptions {
    content: string | HTMLElement
    position: LatLng
    xAnchor?: number
    yAnchor?: number
    zIndex?: number
    map?: Map
  }

  class CustomOverlay {
    constructor(options: CustomOverlayOptions)
    setMap(map: Map | null): void
    setPosition(position: LatLng): void
    setContent(content: string | HTMLElement): void
    getPosition(): LatLng
  }

  namespace event {
    function addListener(
      target: Map | Marker,
      type: string,
      callback: () => void
    ): void
    function removeListener(
      target: Map | Marker,
      type: string,
      callback: () => void
    ): void
  }

  function load(callback: () => void): void

  class MarkerClusterer {
    constructor(options: {
      map: Map
      markers?: Marker[]
      gridSize?: number
      averageCenter?: boolean
      minLevel?: number
      minClusterSize?: number
      styles?: Record<string, unknown>[]
      texts?: ((size: number) => string) | string[]
      calculator?: number[]
    })
    addMarker(marker: Marker): void
    addMarkers(markers: Marker[]): void
    removeMarker(marker: Marker): void
    removeMarkers(markers: Marker[]): void
    clear(): void
    redraw(): void
    getMarkers(): Marker[]
  }
}

interface Window {
  kakao: typeof kakao
}
