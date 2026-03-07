class GatewayClient {
  constructor() {
    this.ws = null;
    this.pending = new Map();
    this.listeners = new Map();
    this.connected = false;
    this.connectPromise = null;
  }

  async connect(url, token) {
    if (this.connectPromise) return this.connectPromise;
    this.connectPromise = this._connect(url, token);
    return this.connectPromise;
  }

  async _connect(url, token) {
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(url);
      this.ws.onopen = () => {
        // Wait for challenge
      };
      this.ws.onmessage = (event) => this._onMessage(JSON.parse(event.data));
      this.ws.onclose = () => {
        this.connected = false;
        this._reconnect(url, token);
      };
      this.ws.onerror = reject;
    });
  }

  _onMessage(msg) {
    if (msg.type === 'event' && msg.event === 'connect.challenge') {
      this._sendConnect(msg.payload.nonce, import.meta.env.VITE_GATEWAY_TOKEN);
      return;
    }
    if (msg.type === 'res') {
      const promise = this.pending.get(msg.id);
      if (promise) {
        promise[msg.ok ? 'resolve' : 'reject'](msg);
        this.pending.delete(msg.id);
      }
      return;
    }
    if (msg.type === 'event') {
      const handler = this.listeners.get(msg.event);
      handler?.(msg.payload);
    }
  }

  _sendConnect(nonce, token) {
    const id = crypto.randomUUID();
    const frame = {
      type: 'req',
      id,
      method: 'connect',
      params: {
        minProtocol: 3,
        maxProtocol: 3,
        client: { id: 'zero-signal-dashboard', version: 'v0.1.0', platform: 'web', mode: 'dashboard' },
        role: 'operator',
        scopes: ['operator.read', 'operator.write'],
        auth: { token }
      }
    };
    this.pending.set(id, {});
    this.ws.send(JSON.stringify(frame));
  }

  async call(method, params) {
    const id = crypto.randomUUID();
    const frame = { type: 'req', id, method, params };
    const promise = new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
    });
    this.ws.send(JSON.stringify(frame));
    return promise;
  }

  on(event, handler) {
    this.listeners.set(event, handler);
  }

  async *watch(method, params, interval = 5000) {
    while (true) {
      try {
        const result = await this.call(method, params);
        yield result.result;
      } catch (e) {
        break;
      }
      await new Promise(r => setTimeout(r, interval));
    }
  }
}

export default new GatewayClient();
