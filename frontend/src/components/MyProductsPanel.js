import { useState, useEffect } from "react";
import axios from "axios";
import { useAuth } from "@/contexts/AuthContext";
import { Card, CardContent } from "@/components/ui/card";
import { Package, ArrowRight, Calendar, Users } from "lucide-react";

const API_URL = process.env.REACT_APP_BACKEND_URL;

export function MyProductsPanel({ onSelectProduct }) {
  const { user, selectProduct, token } = useAuth();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      fetchProducts();
    }
  }, [token]);

  const fetchProducts = async () => {
    try {
      const res = await axios.get(`${API_URL}/api/my-products`);
      setProducts(res.data);
    } catch (error) {
      console.error("Error fetching products:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectProduct = (product) => {
    selectProduct(product);
    if (onSelectProduct) {
      onSelectProduct(product);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#00D4C8]"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8" data-testid="my-products-panel">
      <div>
        <p className="text-xs font-semibold tracking-widest text-[#00D4C8] uppercase mb-2">Product Selection</p>
        <h1 className="text-3xl font-bold text-slate-900 font-['Outfit']">My Products</h1>
        <p className="text-slate-500 mt-1">Select a product to manage its lifecycle</p>
      </div>

      {products.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border border-slate-200">
          <Package className="w-16 h-16 text-slate-300 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-slate-700 mb-2">No Products Assigned</h3>
          <p className="text-slate-500 max-w-md mx-auto">
            {user?.role === 'admin' 
              ? "No products have been created yet. Go to Admin Panel to create your first product."
              : "You haven't been assigned to any products yet. Contact your administrator to get access."}
          </p>
        </div>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {products.map((product, idx) => (
            <Card 
              key={product.id} 
              className="group cursor-pointer card-modern hover:border-[#00D4C8]/50 overflow-hidden card-enter"
              style={{ animationDelay: `${idx * 80}ms` }}
              onClick={() => handleSelectProduct(product)}
              data-testid={`product-card-${product.id}`}
            >
              <CardContent className="p-0">
                <div className="h-1.5 bg-gradient-to-r from-[#00D4C8] to-[#39D98A] group-hover:h-2 transition-all duration-300" />
                <div className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-[#00D4C8]/10 to-[#39D98A]/10 flex items-center justify-center group-hover:scale-110 transition-transform duration-300">
                      <Package className="w-6 h-6 text-[#00D4C8]" />
                    </div>
                    <div className="w-8 h-8 rounded-full bg-slate-50 flex items-center justify-center group-hover:bg-[#00D4C8]/10 transition-colors">
                      <ArrowRight className="w-4 h-4 text-slate-300 group-hover:text-[#00D4C8] group-hover:translate-x-0.5 transition-all" />
                    </div>
                  </div>
                  <h3 className="text-xl font-semibold text-slate-800 mb-2 group-hover:text-[#00D4C8] transition-colors font-['Outfit']">
                    {product.name}
                  </h3>
                  <p className="text-sm text-slate-500 line-clamp-2 mb-4 leading-relaxed">
                    {product.description || "No description available"}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-slate-400 pt-3 border-t border-slate-100">
                    <span className="flex items-center gap-1.5 bg-slate-50 px-2 py-1 rounded-md">
                      <Calendar className="w-3 h-3" />
                      {new Date(product.created_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
