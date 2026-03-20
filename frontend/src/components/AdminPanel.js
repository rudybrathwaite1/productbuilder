import { useState, useEffect } from "react";
import axios from "axios";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Users, Package, Plus, Trash2, Edit2, UserPlus, X, Shield, Briefcase, User, Eye } from "lucide-react";

const API_URL = process.env.REACT_APP_BACKEND_URL;

const ROLE_LABELS = {
  admin: "Admin",
  product_manager: "Product Manager",
  team_member_business: "Team Member (Business)",
  team_member_it: "Team Member (IT)"
};

const ROLE_ICONS = {
  admin: Shield,
  product_manager: Briefcase,
  team_member_business: User,
  team_member_it: User
};

export function AdminPanel() {
  const { user, emulateUser } = useAuth();
  const [users, setUsers] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUserModal, setShowUserModal] = useState(false);
  const [showProductModal, setShowProductModal] = useState(false);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [editingProduct, setEditingProduct] = useState(null);
  const [selectedProductForAssign, setSelectedProductForAssign] = useState(null);
  const [assignedUsers, setAssignedUsers] = useState([]);
  const [emulating, setEmulating] = useState(false);

  // Form states
  const [userForm, setUserForm] = useState({ username: "", password: "", name: "", email: "", role: "team_member_business" });
  const [productForm, setProductForm] = useState({ name: "", description: "" });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [usersRes, productsRes] = await Promise.all([
        axios.get(`${API_URL}/api/admin/users`),
        axios.get(`${API_URL}/api/admin/products`)
      ]);
      setUsers(usersRes.data);
      setProducts(productsRes.data);
    } catch (error) {
      console.error("Error fetching admin data:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateUser = async (e) => {
    e.preventDefault();
    try {
      if (editingUser) {
        await axios.patch(`${API_URL}/api/admin/users/${editingUser.id}`, userForm);
      } else {
        await axios.post(`${API_URL}/api/admin/users`, userForm);
      }
      setShowUserModal(false);
      setEditingUser(null);
      setUserForm({ username: "", password: "", name: "", email: "", role: "team_member_business" });
      fetchData();
    } catch (error) {
      alert(error.response?.data?.detail || "Error saving user");
    }
  };

  const handleCreateProduct = async (e) => {
    e.preventDefault();
    try {
      if (editingProduct) {
        await axios.patch(`${API_URL}/api/admin/products/${editingProduct.id}`, productForm);
      } else {
        await axios.post(`${API_URL}/api/admin/products`, productForm);
      }
      setShowProductModal(false);
      setEditingProduct(null);
      setProductForm({ name: "", description: "" });
      fetchData();
    } catch (error) {
      alert(error.response?.data?.detail || "Error saving product");
    }
  };

  const handleDeleteUser = async (userId) => {
    if (!window.confirm("Are you sure you want to delete this user?")) return;
    try {
      await axios.delete(`${API_URL}/api/admin/users/${userId}`);
      fetchData();
    } catch (error) {
      alert(error.response?.data?.detail || "Error deleting user");
    }
  };

  const handleDeleteProduct = async (productId) => {
    if (!window.confirm("Are you sure you want to delete this product and all its data?")) return;
    try {
      await axios.delete(`${API_URL}/api/admin/products/${productId}`);
      fetchData();
    } catch (error) {
      alert(error.response?.data?.detail || "Error deleting product");
    }
  };

  const openAssignModal = async (product) => {
    setSelectedProductForAssign(product);
    try {
      const res = await axios.get(`${API_URL}/api/admin/products/${product.id}/users`);
      setAssignedUsers(res.data);
    } catch (error) {
      console.error("Error fetching assigned users:", error);
    }
    setShowAssignModal(true);
  };

  const handleAssignUser = async (userId) => {
    try {
      await axios.post(`${API_URL}/api/admin/products/${selectedProductForAssign.id}/users`, { user_id: userId });
      const res = await axios.get(`${API_URL}/api/admin/products/${selectedProductForAssign.id}/users`);
      setAssignedUsers(res.data);
    } catch (error) {
      alert(error.response?.data?.detail || "Error assigning user");
    }
  };

  const handleRemoveUser = async (userId) => {
    try {
      await axios.delete(`${API_URL}/api/admin/products/${selectedProductForAssign.id}/users/${userId}`);
      const res = await axios.get(`${API_URL}/api/admin/products/${selectedProductForAssign.id}/users`);
      setAssignedUsers(res.data);
    } catch (error) {
      alert(error.response?.data?.detail || "Error removing user");
    }
  };

  const openEditUser = (u) => {
    setEditingUser(u);
    setUserForm({ username: u.username, password: "", name: u.name, email: u.email || "", role: u.role });
    setShowUserModal(true);
  };

  const openEditProduct = (p) => {
    setEditingProduct(p);
    setProductForm({ name: p.name, description: p.description || "" });
    setShowProductModal(true);
  };

  const handleEmulateUser = async (userId) => {
    if (!window.confirm("You will be viewing the app as this user. Continue?")) return;
    setEmulating(true);
    try {
      await emulateUser(userId);
      // The page will reload/redirect automatically via AuthContext
    } catch (error) {
      alert(error.response?.data?.detail || "Error emulating user");
      setEmulating(false);
    }
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>;
  }

  return (
    <div className="space-y-8" data-testid="admin-panel">
      <div>
        <p className="text-xs font-semibold tracking-widest text-[#00D4C8] uppercase mb-2">Administration</p>
        <h1 className="text-3xl font-bold text-slate-900 font-['Outfit']">Admin Panel</h1>
        <p className="text-slate-500 mt-1">Manage users, products, and access permissions</p>
      </div>

      <Tabs defaultValue="users" className="w-full">
        <TabsList className="mb-6">
          <TabsTrigger value="users" className="flex items-center gap-2" data-testid="users-tab">
            <Users className="w-4 h-4" /> Users ({users.length})
          </TabsTrigger>
          <TabsTrigger value="products" className="flex items-center gap-2" data-testid="products-tab">
            <Package className="w-4 h-4" /> Products ({products.length})
          </TabsTrigger>
        </TabsList>

        {/* Users Tab */}
        <TabsContent value="users">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold text-slate-800">User Management</h2>
            <Button onClick={() => { setEditingUser(null); setUserForm({ username: "", password: "", name: "", email: "", role: "team_member_business" }); setShowUserModal(true); }} data-testid="add-user-btn">
              <Plus className="w-4 h-4 mr-2" /> Add User
            </Button>
          </div>
          <div className="grid gap-4">
            {users.map((u) => {
              const RoleIcon = ROLE_ICONS[u.role] || User;
              return (
                <Card key={u.id} className="hover:shadow-md transition-shadow" data-testid={`user-card-${u.id}`}>
                  <CardContent className="p-4 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center ${u.role === 'admin' ? 'bg-purple-100 text-purple-600' : u.role === 'product_manager' ? 'bg-blue-100 text-blue-600' : 'bg-slate-100 text-slate-600'}`}>
                        <RoleIcon className="w-5 h-5" />
                      </div>
                      <div>
                        <p className="font-medium text-slate-800">{u.name}</p>
                        <p className="text-sm text-slate-500">@{u.username} • {ROLE_LABELS[u.role]}</p>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      {u.id !== user.id && (
                        <Button variant="ghost" size="sm" onClick={() => handleEmulateUser(u.id)} disabled={emulating} title="View as this user" data-testid={`emulate-user-${u.id}`}>
                          <Eye className="w-4 h-4" />
                        </Button>
                      )}
                      <Button variant="ghost" size="sm" onClick={() => openEditUser(u)} data-testid={`edit-user-${u.id}`}>
                        <Edit2 className="w-4 h-4" />
                      </Button>
                      {u.id !== user.id && (
                        <Button variant="ghost" size="sm" className="text-red-500 hover:text-red-700" onClick={() => handleDeleteUser(u.id)} data-testid={`delete-user-${u.id}`}>
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </TabsContent>

        {/* Products Tab */}
        <TabsContent value="products">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold text-slate-800">Product Management</h2>
            <Button onClick={() => { setEditingProduct(null); setProductForm({ name: "", description: "" }); setShowProductModal(true); }} data-testid="add-product-btn">
              <Plus className="w-4 h-4 mr-2" /> Add Product
            </Button>
          </div>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {products.map((p) => (
              <Card key={p.id} className="hover:shadow-md transition-shadow" data-testid={`product-card-${p.id}`}>
                <CardHeader className="pb-2">
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Package className="w-5 h-5 text-[#00D4C8]" />
                    {p.name}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-slate-500 mb-4 line-clamp-2">{p.description || "No description"}</p>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={() => openAssignModal(p)} data-testid={`assign-users-${p.id}`}>
                      <UserPlus className="w-4 h-4 mr-1" /> Assign Users
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => openEditProduct(p)} data-testid={`edit-product-${p.id}`}>
                      <Edit2 className="w-4 h-4" />
                    </Button>
                    <Button variant="ghost" size="sm" className="text-red-500 hover:text-red-700" onClick={() => handleDeleteProduct(p.id)} data-testid={`delete-product-${p.id}`}>
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
            {products.length === 0 && (
              <div className="col-span-full text-center py-12 text-slate-500">
                No products yet. Click "Add Product" to create one.
              </div>
            )}
          </div>
        </TabsContent>
      </Tabs>

      {/* User Modal */}
      <Dialog open={showUserModal} onOpenChange={setShowUserModal}>
        <DialogContent data-testid="user-modal">
          <DialogHeader>
            <DialogTitle>{editingUser ? "Edit User" : "Create User"}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleCreateUser} className="space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-700">Username</label>
              <Input value={userForm.username} onChange={(e) => setUserForm({ ...userForm, username: e.target.value })} required disabled={!!editingUser} data-testid="user-username" />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">{editingUser ? "New Password (leave blank to keep)" : "Password"}</label>
              <Input type="password" value={userForm.password} onChange={(e) => setUserForm({ ...userForm, password: e.target.value })} required={!editingUser} data-testid="user-password" />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">Full Name</label>
              <Input value={userForm.name} onChange={(e) => setUserForm({ ...userForm, name: e.target.value })} required data-testid="user-name" />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">Email</label>
              <Input type="email" value={userForm.email} onChange={(e) => setUserForm({ ...userForm, email: e.target.value })} data-testid="user-email" />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">Role</label>
              <Select value={userForm.role} onValueChange={(v) => setUserForm({ ...userForm, role: v })}>
                <SelectTrigger data-testid="user-role">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="admin">Admin</SelectItem>
                  <SelectItem value="product_manager">Product Manager</SelectItem>
                  <SelectItem value="team_member_business">Team Member (Business)</SelectItem>
                  <SelectItem value="team_member_it">Team Member (IT)</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex gap-2 justify-end">
              <Button type="button" variant="outline" onClick={() => setShowUserModal(false)}>Cancel</Button>
              <Button type="submit" data-testid="save-user-btn">{editingUser ? "Update" : "Create"}</Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Product Modal */}
      <Dialog open={showProductModal} onOpenChange={setShowProductModal}>
        <DialogContent data-testid="product-modal">
          <DialogHeader>
            <DialogTitle>{editingProduct ? "Edit Product" : "Create Product"}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleCreateProduct} className="space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-700">Product Name</label>
              <Input value={productForm.name} onChange={(e) => setProductForm({ ...productForm, name: e.target.value })} required data-testid="product-name" />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700">Description</label>
              <Input value={productForm.description} onChange={(e) => setProductForm({ ...productForm, description: e.target.value })} data-testid="product-description" />
            </div>
            <div className="flex gap-2 justify-end">
              <Button type="button" variant="outline" onClick={() => setShowProductModal(false)}>Cancel</Button>
              <Button type="submit" data-testid="save-product-btn">{editingProduct ? "Update" : "Create"}</Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Assign Users Modal */}
      <Dialog open={showAssignModal} onOpenChange={setShowAssignModal}>
        <DialogContent className="max-w-lg" data-testid="assign-modal">
          <DialogHeader>
            <DialogTitle>Assign Users to {selectedProductForAssign?.name}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-700 mb-2 block">Add User</label>
              <Select onValueChange={(userId) => handleAssignUser(userId)}>
                <SelectTrigger data-testid="assign-user-select">
                  <SelectValue placeholder="Select a user to add..." />
                </SelectTrigger>
                <SelectContent>
                  {users.filter(u => !assignedUsers.find(au => au.id === u.id)).map(u => (
                    <SelectItem key={u.id} value={u.id}>{u.name} (@{u.username})</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-sm font-medium text-slate-700 mb-2 block">Assigned Users ({assignedUsers.length})</label>
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {assignedUsers.map(u => (
                  <div key={u.id} className="flex items-center justify-between p-2 bg-slate-50 rounded-lg" data-testid={`assigned-user-${u.id}`}>
                    <div className="flex items-center gap-2">
                      <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center text-sm font-medium">
                        {u.name.charAt(0)}
                      </div>
                      <div>
                        <p className="text-sm font-medium">{u.name}</p>
                        <p className="text-xs text-slate-500">{ROLE_LABELS[u.role]}</p>
                      </div>
                    </div>
                    <Button variant="ghost" size="sm" className="text-red-500" onClick={() => handleRemoveUser(u.id)} data-testid={`remove-user-${u.id}`}>
                      <X className="w-4 h-4" />
                    </Button>
                  </div>
                ))}
                {assignedUsers.length === 0 && (
                  <p className="text-sm text-slate-500 text-center py-4">No users assigned yet</p>
                )}
              </div>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
