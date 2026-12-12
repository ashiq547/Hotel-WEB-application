import { apiError } from '../services/api';
﻿import { FormEvent, useEffect, useState } from 'react';
import { GuestBookingModal } from '../components/GuestBookingModal';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';

type Permission = 'viewer' | 'creator' | 'editor' | 'coordinator';
type Group = { Group_ID: number; Name: string; Owner_ID: number; Permission: Permission | null };
type Member = { Guest_ID: number; Permission: Permission; Full_Name: string };
type SharedBooking = { Reservation_ID: number; Room_ID: number; Check_In_Date: string; Check_Out_Date: string; Reservation_Status: string; Assignee_ID: number | null };
type Detail = Group & { members: Member[]; reservations: SharedBooking[] };
const input = 'rounded border border-acc-300 bg-white px-3 py-2 text-sm dark:border-acc-700 dark:bg-acc-900';
const button = 'rounded border border-acc-300 px-3 py-2 text-sm hover:bg-acc-100 disabled:opacity-40 dark:border-acc-700 dark:hover:bg-acc-800';
const permissions: Permission[] = ['viewer', 'creator', 'editor', 'coordinator'];

export function BookingGroupsPage() {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [groups, setGroups] = useState<Group[]>([]);
  const [id, setId] = useState<number>();
  const [group, setGroup] = useState<Detail>();
  const [name, setName] = useState('');
  const [guestId, setGuestId] = useState('');
  const [permission, setPermission] = useState<Permission>('viewer');
  const [booking, setBooking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [revision, setRevision] = useState(0);
  const refresh = () => setRevision(value => value + 1);
  const showError = (err: unknown) => setError(apiError(err) ?? 'The request could not be completed.');

  useEffect(() => {
    let current = true;
    setLoading(true);
    setError('');
    const load = async () => {
      try {
        const { data } = await api.get<Group[]>('/booking-groups');
        if (!current) return;
        setGroups(data);
        if (id === undefined) return;
        if (!data.some(item => item.Group_ID === id)) {
          setGroup(undefined);
          setError('This group was deleted or you no longer have access.');
          return;
        }
        const detail = await api.get<Detail>('/booking-groups/' + id);
        if (current) setGroup(detail.data);
      } catch (err) {
        if (current) {
          setGroup(undefined);
          setGroups([]);
          showError(err);
        }
      } finally {
        if (current) setLoading(false);
      }
    };
    void load();
    return () => { current = false; };
  }, [id, revision]);

  const act = async (fn: () => Promise<unknown>) => {
    setBusy(true);
    setError('');
    try { await fn(); refresh(); }
    catch (err) { showError(err); }
    finally { setBusy(false); }
  };

  const create = (event: FormEvent) => {
    event.preventDefault();
    void act(async () => {
      const { data } = await api.post('/booking-groups', { name });
      setName('');
      setGroup(undefined);
      setId(data.Group_ID);
    });
  };

  const owner = group?.Owner_ID === user?.id;
  const canCreate = owner || (group?.Permission && group.Permission !== 'viewer');
  const canEdit = owner || group?.Permission === 'editor' || group?.Permission === 'coordinator';
  const canAssign = owner || group?.Permission === 'coordinator';

  return <div className="space-y-5">
    <h1 className="text-2xl font-bold">Booking groups</h1>
    <p className="text-sm text-acc-500">Your guest ID is <strong>{user?.id}</strong>. Share it with a group owner to join their group.</p>
    {error && <p role="alert" className="text-red-600">{error}</p>}
    <form onSubmit={create} className="flex flex-wrap items-end gap-2">
      <label className="grid gap-1 text-sm">New group name<input className={input} required maxLength={100} value={name} onChange={e => setName(e.target.value)} /></label>
      <button className={button} disabled={busy}>Create group</button>
    </form>
    {loading && <p role="status">Loading booking groups...</p>}
    {!loading && !error && !groups.length && <p>No groups yet. Create one or share your guest ID with an owner.</p>}
    {!loading && error && <button className={button} onClick={refresh}>Retry</button>}
    <nav aria-label="Your groups" className="flex flex-wrap gap-2">
      {groups.map(item => <button className={button} key={item.Group_ID} disabled={busy || id === item.Group_ID}
        onClick={() => { setGroup(undefined); setId(item.Group_ID); setError(''); }}>{item.Name}</button>)}
    </nav>
    {!loading && group && <section className="space-y-5 rounded border border-acc-200 p-4 dark:border-acc-800">
      <header className="flex flex-wrap items-center gap-2">
        <h2 className="mr-auto text-lg font-semibold">{group.Name} · {owner ? 'Owner' : group.Permission}</h2>
        {canCreate && <button className={button} onClick={() => setBooking(true)}>Book a room</button>}
        {owner && <>
          <button className={button} disabled={busy} onClick={() => {
            const next = window.prompt('Group name', group.Name);
            if (next?.trim()) void act(() => api.put('/booking-groups/' + group.Group_ID, { name: next }));
          }}>Rename</button>
          <button className={button} disabled={busy} onClick={() => {
            if (window.confirm('Delete this group? Members will lose access to its shared reservations.')) void act(async () => {
              await api.delete('/booking-groups/' + group.Group_ID);
              setId(undefined);
              setGroup(undefined);
            });
          }}>Delete group</button>
        </>}
      </header>
      <div className="space-y-2">
        <h3 className="font-semibold">Members</h3>
        {group.members.length === 0 && <p className="text-sm text-acc-500">No members have been added.</p>}
        {group.members.map(member => <div className="flex items-center gap-2 text-sm" key={member.Guest_ID}>
          <span>{member.Full_Name} · #{member.Guest_ID} · {member.Permission}</span>
          {owner && <button className={button} disabled={busy} onClick={() => act(() =>
            api.delete('/booking-groups/' + group.Group_ID + '/members/' + member.Guest_ID))}>Remove</button>}
        </div>)}
        {owner && <form className="flex flex-wrap items-end gap-2" onSubmit={event => {
          event.preventDefault();
          void act(async () => {
            await api.put('/booking-groups/' + group.Group_ID + '/members/' + guestId, { permission });
            setGuestId('');
          });
        }}>
          <label className="grid gap-1 text-sm">Guest ID<input className={input} type="number" min={1} required value={guestId} onChange={e => setGuestId(e.target.value)} /></label>
          <label className="grid gap-1 text-sm">Permission<select className={input} value={permission} onChange={e => setPermission(e.target.value as Permission)}>
            {permissions.map(value => <option value={value} key={value}>{value}</option>)}
          </select></label>
          <button className={button} disabled={busy}>Save membership</button>
        </form>}
      </div>
      <div className="space-y-2">
        <h3 className="font-semibold">Shared reservations</h3>
        {group.reservations.length === 0 && <p className="text-sm text-acc-500">No shared reservations yet.</p>}
        {group.reservations.map(record => <div key={record.Reservation_ID} className="flex flex-wrap items-center gap-2 border-t border-acc-200 py-2 text-sm dark:border-acc-800">
          <span className="mr-auto">#{record.Reservation_ID} · Room #{record.Room_ID} · {record.Check_In_Date} to {record.Check_Out_Date} · {record.Reservation_Status}</span>
          {canAssign ? <label>Assignee <select className={input} disabled={busy} value={record.Assignee_ID ?? ''} onChange={e => {
            const value = e.target.value;
            void act(() => api.put('/booking-groups/' + group.Group_ID + '/reservations/' + record.Reservation_ID + '/assignee', { guestId: value ? Number(value) : null }));
          }}>
            <option value="">Unassigned</option><option value={group.Owner_ID}>Owner</option>
            {group.members.map(member => <option key={member.Guest_ID} value={member.Guest_ID}>{member.Full_Name}</option>)}
          </select></label> : <span>Assignee {record.Assignee_ID ? '#' + record.Assignee_ID : 'unassigned'}</span>}
          {canEdit && record.Reservation_Status === 'Confirmed' && <button className={button} disabled={busy} onClick={() => {
            if (window.confirm('Cancel this reservation?')) void act(() => api.put('/reservations/' + record.Reservation_ID, { Reservation_Status: 'Cancelled' }));
          }}>Cancel reservation</button>}
        </div>)}
      </div>
      <GuestBookingModal isOpen={booking} onClose={() => setBooking(false)} groupId={group.Group_ID} onBookingSuccess={refresh} />
    </section>}
  </div>;
}
