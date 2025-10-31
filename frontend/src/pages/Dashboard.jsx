import React, { useEffect, useState } from "react";
import {
  getAllEquipment,
  searchEquipment,
  requestLoan,
  getLoans,
  approveLoan,
} from "../services/api";
import { getUserFromToken } from "../services/auth";
import { Card, Button, Row, Col, Form, Badge } from "react-bootstrap";
import * as bootstrap from "bootstrap";
import { addEquipment } from "../services/api";


function Dashboard() {
  const [equipment, setEquipment] = useState([]);
  const [loans, setLoans] = useState([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [availableOnly, setAvailableOnly] = useState(false);
  const user = getUserFromToken();
  const token = localStorage.getItem("token");

  const fetchEquipment = async () => {
    const res = await getAllEquipment();
    setEquipment(res.data);
  };

  const fetchLoans = async () => {
    if (!token) return;
    const res = await getLoans(token);
    setLoans(res.data);
  };

  const handleBorrow = async (id) => {
    await requestLoan({ equipment_id: id, quantity: 1 }, token);
    fetchLoans();
  };

  const handleApprove = async (id, action) => {
    await approveLoan(id, action, token);
    fetchLoans();
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    const res = await searchEquipment({
      name: search || undefined,
      category: category || undefined,
      available: availableOnly,
    });
    setEquipment(res.data);
  };

  useEffect(() => {
    fetchEquipment();
    fetchLoans();
  }, []);

  return (
    <div className="d-flex justify-content-center align-items-start w-100">
    <div
      className="container bg-light p-4 rounded shadow-sm"
      style={{ maxWidth: "1200px", marginTop: "20px" }}
    >

      <h2 className="text-center mb-4 fw-bold text-primary">
        Equipment Dashboard
      </h2>

      {/* Filter Section */}
      <Form className="row g-3 mb-5" onSubmit={handleSearch}>
        <Form.Group as={Col} md={4}>
          <Form.Control
            placeholder="Search by name"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </Form.Group>
        <Form.Group as={Col} md={3}>
          <Form.Control
            placeholder="Filter by category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          />
        </Form.Group>
        <Form.Group
          as={Col}
          md={3}
          className="d-flex align-items-center gap-2"
        >
          <Form.Check
            type="checkbox"
            checked={availableOnly}
            onChange={(e) => setAvailableOnly(e.target.checked)}
            label="Available only"
          />
        </Form.Group>
        <Col md={2}>
          <Button type="submit" className="w-100" variant="primary">
            Search
          </Button>
        </Col>
      </Form>

      {/* Add Equipment Button for Admins */}
      {user?.role === "admin" && (
        <div className="text-end mb-4">
          <button
            className="btn btn-primary shadow-sm"
            data-bs-toggle="modal"
            data-bs-target="#addEquipmentModal"
          >
            ➕ Add Equipment
          </button>
        </div>
      )}

      <div
  className="modal fade"
  id="addEquipmentModal"
  tabIndex="-1"
  aria-labelledby="addEquipmentLabel"
  aria-hidden="true"
>
  <div className="modal-dialog">
    <div className="modal-content">
      <div className="modal-header">
        <h5 className="modal-title" id="addEquipmentLabel">
          Add New Equipment
        </h5>
        <button type="button" className="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div className="modal-body">
        <form id="addEquipmentForm">
          <div className="mb-3">
            <label>Name</label>
            <input type="text" className="form-control" id="equipName" required />
          </div>
          <div className="mb-3">
            <label>Category</label>
            <input type="text" className="form-control" id="equipCategory" required />
          </div>
          <div className="mb-3">
            <label>Quantity</label>
            <input type="number" className="form-control" id="equipQty" required />
          </div>
          <div className="mb-3">
            <label>Condition</label>
            <input type="text" className="form-control" id="equipCondition" />
          </div>
        </form>
      </div>
      <div className="modal-footer">
        <button type="button" className="btn btn-secondary" data-bs-dismiss="modal">
          Cancel
        </button>
        <button
          type="button"
          className="btn btn-success"
          onClick={async () => {
            const data = {
              name: document.getElementById("equipName").value,
              category: document.getElementById("equipCategory").value,
              quantity_total: parseInt(document.getElementById("equipQty").value),
              condition_status: document.getElementById("equipCondition").value,
            };
            try {
              await addEquipment(data, token);
              alert("Equipment added successfully!");
              fetchEquipment();
              const modal = bootstrap.Modal.getInstance(document.getElementById("addEquipmentModal"));
              modal.hide();
            } catch (err) {
              alert("Failed to add equipment");
            }
          }}
        >
          Add
        </button>
      </div>
    </div>
  </div>
</div>


      {/* Equipment Cards */}
      <Row xs={1} sm={2} md={3} lg={4} className="g-4">
        {equipment.map((item) => (
          <Col key={item.id}>
            <Card className="shadow-sm border-0 h-100">
              <Card.Body>
                <Card.Title className="fw-bold text-secondary">
                  {item.name}
                </Card.Title>
                <Card.Subtitle className="mb-2 text-muted">
                  {item.category}
                </Card.Subtitle>
                <Card.Text className="small">
                  <strong>Condition:</strong> {item.condition_status} <br />
                  <strong>Available:</strong> {item.quantity_available}
                </Card.Text>
                {user?.role === "student" && (
                  <Button
                    size="sm"
                    variant="success"
                    onClick={() => handleBorrow(item.id)}
                    disabled={item.quantity_available < 1}
                  >
                    {item.quantity_available > 0
                      ? "Borrow"
                      : "Unavailable"}
                  </Button>
                )}
              </Card.Body>
            </Card>
          </Col>
        ))}
      </Row>

      {/* Loans Section */}
      {loans.length > 0 && (
        <div className="mt-5">
          <h4 className="fw-bold text-secondary mb-3">Loan Requests</h4>
          <div className="table-responsive">
            <table className="table table-hover align-middle">
              <thead className="table-dark">
                <tr>
                  <th>ID</th>
                  <th>Equipment</th>
                  <th>Borrower</th>
                  <th>Status</th>
                  <th>Quantity</th>
                  <th>Due Date</th>
                  {user?.role === "admin" && <th>Action</th>}
                </tr>
              </thead>
              <tbody>
                {loans.map((loan) => (
                  <tr key={loan.id}>
                    <td>{loan.id}</td>
                    <td>{loan.equipment_name /*|| loan.equipment_id*/}</td>
                    <td>{loan.student_name /*|| "Student"*/}</td>
                    <td>
                      <Badge
                        bg={
                          loan.status === "approved"
                            ? "success"
                            : loan.status === "rejected"
                            ? "danger"
                            : "warning"
                        }
                      >
                        {loan.status}
                      </Badge>
                    </td>
                    <td>{loan.quantity}</td>
                    <td>
                      {loan.due_date
                        ? new Date(loan.due_date).toLocaleDateString()
                        : "-"}
                    </td>
                    {["admin", "teacher"].includes(user?.role) && loan.status === "requested" && (
                      <td>
                        <Button
                          size="sm"
                          variant="success"
                          className="me-2"
                          onClick={() => handleApprove(loan.id, "approve")}
                        >
                          Approve
                        </Button>
                        <Button
                          size="sm"
                          variant="danger"
                          onClick={() => handleApprove(loan.id, "reject")}
                        >
                          Reject
                        </Button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
    </div>
  );
}

export default Dashboard;
