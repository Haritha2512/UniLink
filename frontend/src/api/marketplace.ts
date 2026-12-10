import api from './client'

export interface ListingData {
  id: string
  title: string
  description: string
  category: string
  price: number
  condition: string
  images: string[]
  seller_id: string
  seller_name: string
  seller_email: string
  status: 'available' | 'sold'
  is_seller: boolean
  created_at: string
  updated_at: string
}

export interface ListingSearchResponse {
  items: ListingData[]
  total: number
  page: number
  pages: number
}

export interface ListingSearchParams {
  category?: string
  condition?: string
  item_status?: string
  min_price?: number
  max_price?: number
  query?: string
  page?: number
  limit?: number
}

export const marketplaceApi = {
  createListing: (formData: FormData) =>
    api.post<ListingData>('/api/v1/marketplace/create', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  listItems: (params: ListingSearchParams) =>
    api.get<ListingSearchResponse>('/api/v1/marketplace/list', { params }),

  getItemDetail: (id: string) =>
    api.get<ListingData>(`/api/v1/marketplace/${id}`),

  updateListing: (id: string, data: Partial<ListingData>) =>
    api.put<ListingData>(`/api/v1/marketplace/${id}/update`, data),

  markAsSold: (id: string) =>
    api.put<ListingData>(`/api/v1/marketplace/${id}/mark-sold`),

  deleteListing: (id: string) =>
    api.delete<{ message: string }>(`/api/v1/marketplace/${id}`),

  getMyListings: () =>
    api.get<ListingData[]>('/api/v1/marketplace/my-listings'),
}
