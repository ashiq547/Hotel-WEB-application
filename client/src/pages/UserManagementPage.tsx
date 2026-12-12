import { apiError } from '../services/api';
import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

type Collection = 'users' | 'records' | 'groups' | 'activity';
type Row = Record<string, string | number | null>;
type AccountDetail = { account: Row; records: Row[]; groups: Row[]; sessions: Row[]; activity: Row[] };
const columns: Record<Collection, string[]> = {
  users: ['id', 'name', 'email', 'type', 'role', 'banned', 'reason'],
  records: ['id', 'guest', 'roomId', 'booked', 'status', 'groupId'],
  groups: ['id', 'name', 'owner', 'created'],
  activity: ['time', 'event', 'actorType', 'actorId', 'subject', 'ip', 'browser'],
};
const filters: Record<Collection, string[]> = {
  users: ['role', 'status'], records: ['status', 'groupId', 'guestId'],
  groups: ['ownerId'], activity: ['event', 'ip', 'actorId', 'from', 'to'],
};
const labels: Record<string, string> = {
  id: 'ID', groupId: 'Group ID', guestId: 'Guest ID', roomId: 'Room ID', ownerId: 'Owner ID',
  actorType: 'Account type', actorId: 'Account ID', ip: 'IP address', banned: 'Status',
  newUsers: 'New users (7 days)', newRecords: 'New reservations (7 days)', newGroups: 'New groups (7 days)',
  records: 'Reservations', users: 'Accounts', groups: 'Booking groups', activity: 'Activity',
};
const label = (key: string) => labels[key] ?? key.charAt(0).toUpperCase() + key.slice(1);
const input = 'rounded border border-acc-300 bg-white px-3 py-2 text-sm dark:border-acc-700 dark:bg-acc-900';
const button = 'rounded border border-acc-300 px-3 py-2 text-sm hover:bg-acc-100 disabled:opacity-40 dark:border-acc-700 dark:hover:bg-acc-800';
const keyOf = (row: Row) => row.type ? row.type + ':' + row.id : String(row.id);

function Table({ rows, fields, controls }: { rows: Row[]; fields?: string[]; controls?: (row: Row) => React.ReactNode }) {
  if (!rows.length) return <p className="p-4 text-sm text-acc-500">No results.</p>;
  const keys = fields ?? Object.keys(rows[0]);
  return <div className="overflow-auto rounded border border-acc-200 dark:border-acc-800">
    <table className="w-full text-left text-sm">
      <thead className="bg-acc-100 dark:bg-acc-800"><tr>{controls && <th className="p-3">Actions</th>}{keys.map(k => <th className="p-3" key={k}>{label(k)}</th>)}</tr></thead>
      <tbody>{rows.map((row, index) => <tr className="border-t border-acc-200 dark:border-acc-800" key={index}>
        {controls && <td className="p-3">{controls(row)}</td>}
        {keys.map(k => <td className="p-3 min-w-24 break-words" key={k}>{k === 'banned' ? (row[k] ? 'Banned' : 'Active') : row[k] ?? '—'}</td>)}
      </tr>)}</tbody>
    </table>
  </div>;
}

export function UserManagementPage() {
  const { user } = useAuth();
  const [tab, setTab] = useState<Collection | 'security'>('users');
  const [stats, setStats] = useState<Row>({});
  const [security, setSecurity] = useState<{ byIp: Row[]; byAccount: Row[] }>();
  const [query, setQuery] = useState<Record<string, string>>({});
  const [page, setPage] = useState(1);
  const [data, setData] = useState<{ rows: Row[]; total: number }>({ rows: [], total: 0 });
  const [selected, setSelected] = useState<string[]>([]);
  const [detail, setDetail] = useState<AccountDetail>();
  const [version, setVersion] = useState(0);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const report = (err: unknown) => setError(apiError(err) ?? 'The request could not be completed.');

  useEffect(() => { api.get('/admin/overview').then(r => setStats(r.data)).catch(report); }, [version]);
  useEffect(() => {
    let active = true;
    setLoading(true);
    setData({ rows: [], total: 0 });
    setSecurity(undefined);
    setSelected([]);
    const fetch = tab === 'security' ? api.get('/admin/security') : api.get('/admin/list/' + tab, { params: { ...query, page } });
    fetch.then(r => {
      if (!active) return;
      if (tab === 'security') setSecurity(r.data);
      else setData(r.data);
    }).catch(err => { if (active) report(err); }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [tab, query, page, version]);

  const action = async (fn: () => Promise<unknown>, reload = true) => {
    setBusy(true);
    setError('');
    try {
      await fn();
      if (reload) {
        setSelected([]);
        setVersion(v => v + 1);
      }
    } catch (err) { report(err); }
    finally { setBusy(false); }
  };

  const changeFilter = (key: string, value: string) => {
    setQuery(current => ({ ...current, [key]: value }));
    setPage(1);
    setSelected([]);
  };
  const viewAccount = async (row: Row) => {
    const result = await api.get('/admin/accounts/' + row.type + '/' + row.id);
    setDetail(result.data);
  };
  const ban = (operation: 'ban' | 'unban') => {
    const reason = window.prompt(operation === 'ban' ? 'Enter a ban reason' : 'Enter an unban reason');
    if (!reason?.trim()) return;
    void action(async () => {
      await api.post('/admin/accounts/bulk/' + operation, {
        ids: selected.map(key => { const [kind, id] = key.split(':'); return [kind.toLowerCase(), Number(id)]; }),
        reason,
      });
      setDetail(undefined);
    });
  };
  const moderate = () => {
    if (window.confirm('Delete the selected ' + label(tab).toLowerCase() + '?')) {
      void action(() => api.post('/admin/moderate/' + tab, { ids: selected.map(Number) }));
    }
  };
  const download = () => void action(async () => {
    const result = await api.get('/admin/export/' + tab, { params: query, responseType: 'blob' });
    const url = URL.createObjectURL(result.data);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = tab + '.csv';
    anchor.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }, false);

  const account = detail?.account;
  const isSelf = account?.type === user?.type && Number(account?.id) === Number(user?.id);
  const eligible = data.rows.filter(row => selected.includes(keyOf(row)));
  return <div className="mx-auto max-w-7xl space-y-5 p-5">
    <h1 className="text-2xl font-bold">Administration</h1>
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      {Object.entries(stats).map(([key, value]) => <div className="rounded border border-acc-200 p-3 dark:border-acc-800" key={key}>
        <div className="text-sm text-acc-500">{label(key)}</div><strong className="text-2xl">{value}</strong>
      </div>)}
    </div>
    <nav aria-label="Admin sections" className="flex flex-wrap gap-2">
      {(['users', 'records', 'groups', 'activity', 'security'] as const).map(item =>
        <button key={item} className={button} disabled={busy || tab === item} aria-current={tab === item ? 'page' : undefined}
          onClick={() => { setTab(item); setPage(1); setQuery({}); setSelected([]); setDetail(undefined); setError(''); }}>{label(item)}</button>)}
    </nav>
    {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
    {tab === 'security' ? <>
      {loading && <p role="status">Loading security activity…</p>}
      <h2 className="font-semibold">Failed sign-ins by IP address · last 7 days</h2><Table rows={security?.byIp ?? []} />
      <h2 className="font-semibold">Failed sign-ins by account · last 7 days</h2><Table rows={security?.byAccount ?? []} />
    </> : <>
      <div className="flex flex-wrap items-end gap-2">
        <label className="grid gap-1 text-sm">Search<input className={input} value={query.q ?? ''} onChange={e => changeFilter('q', e.target.value)} /></label>
        {filters[tab].map(key => {
          const options = key === 'role' ? ['User', 'Admin']
            : key === 'status' ? (tab === 'users' ? ['active', 'banned'] : ['Confirmed', 'Checked In', 'Checked Out', 'Cancelled', 'Pending']) : null;
          return <label key={key} className="grid gap-1 text-sm">{label(key)}{options
            ? <select className={input} value={query[key] ?? ''} onChange={e => changeFilter(key, e.target.value)}>
              <option value="">All</option>{options.map(value => <option key={value}>{value}</option>)}
            </select>
            : <input className={input} type={key === 'from' || key === 'to' ? 'datetime-local' : 'text'}
              value={query[key] ?? ''} onChange={e => changeFilter(key, e.target.value)} />}</label>;
        })}
        {tab !== 'groups' && <button className={button} disabled={busy} onClick={download}>Export CSV</button>}
      </div>
      {tab === 'users' && <div className="flex gap-2">
        <button className={button} disabled={busy || !eligible.length || eligible.some(r => r.banned || r.role === 'Admin')} onClick={() => ban('ban')}>Ban selected</button>
        <button className={button} disabled={busy || !eligible.length || eligible.some(r => !r.banned)} onClick={() => ban('unban')}>Unban selected</button>
      </div>}
      {(tab === 'records' || tab === 'groups') && <button className={button} disabled={busy || !selected.length} onClick={moderate}>Delete selected</button>}
      {loading ? <p role="status">Loading {label(tab).toLowerCase()}…</p> :
        <Table rows={data.rows} fields={columns[tab]} controls={tab === 'activity' ? undefined : row => <div className="flex items-center gap-2">
          <input type="checkbox" aria-label={'Select ' + keyOf(row)} checked={selected.includes(keyOf(row))}
            onChange={e => setSelected(e.target.checked ? [...selected, keyOf(row)] : selected.filter(k => k !== keyOf(row)))} />
          {tab === 'users' && <button className={button} disabled={busy} onClick={() => action(() => viewAccount(row), false)}>Details</button>}
        </div>} />}
      <div className="flex items-center gap-3">
        <button className={button} disabled={page === 1 || loading} onClick={() => { setPage(page - 1); setSelected([]); }}>Previous</button>
        <span className="text-sm">Page {page} · {data.total} results</span>
        <button className={button} disabled={page * 25 >= data.total || loading} onClick={() => { setPage(page + 1); setSelected([]); }}>Next</button>
      </div>
    </>}
    {detail && account && <section className="space-y-4 rounded border border-acc-300 p-4 dark:border-acc-700">
      <header className="flex flex-wrap items-center gap-3"><h2 className="mr-auto text-lg font-semibold">{account.name} · {account.type} #{account.id}</h2>
        {!isSelf && <label>Role <select className={input} disabled={busy} value={String(account.role)}
          onChange={e => { const role = e.target.value; void action(async () => {
            await api.put('/users/' + String(account.type).toLowerCase() + '/' + account.id + '/role', { role }); await viewAccount(account);
          }); }}>
          {['User', 'Admin'].map(role => <option key={role}>{role}</option>)}
        </select></label>}
        <button className={button} disabled={busy} onClick={() => action(async () => {
          await api.post('/admin/accounts/' + account.type + '/' + account.id + '/revoke');
          await viewAccount(account);
        })}>Revoke sessions</button>
        <button className={button} onClick={() => setDetail(undefined)}>Close details</button>
      </header>
      {(['records', 'groups', 'sessions', 'activity'] as const).map(section =>
        <div key={section}><h3 className="mb-2 font-semibold">{label(section)}</h3><Table rows={detail[section]} /></div>)}
    </section>}
  </div>;
}
